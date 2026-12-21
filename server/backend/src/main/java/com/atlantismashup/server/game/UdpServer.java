package com.atlantismashup.server.game;

import io.netty.bootstrap.Bootstrap;
import io.netty.buffer.Unpooled;
import io.netty.channel.Channel;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.MultiThreadIoEventLoopGroup;
import io.netty.channel.SimpleChannelInboundHandler;
import io.netty.channel.nio.NioIoHandler;
import io.netty.channel.socket.DatagramPacket;
import io.netty.channel.socket.nio.NioDatagramChannel;
import jakarta.annotation.PostConstruct;
import jakarta.annotation.PreDestroy;
import java.net.InetSocketAddress;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/**
 * Game traffic over UDP: 8 bytes of session key, then one message.
 * NOT ENCRYPTED YET, so it is bound to this PC only (see architecture/server/communication).
 */
@Component
class UdpServer {

    private record Peer(Channel channel, InetSocketAddress address) implements GameConnection {
        @Override
        public void send(byte[] message) {
            channel.writeAndFlush(new DatagramPacket(Unpooled.wrappedBuffer(message), address));
        }

        @Override
        public void close() {
            // nothing to close: UDP has no connection
        }

        @Override
        public String transport() {
            return "UDP";
        }
    }

    private final World world;
    private final int port;
    private final String address;
    private final MultiThreadIoEventLoopGroup group = new MultiThreadIoEventLoopGroup(1, NioIoHandler.newFactory());

    UdpServer(World world, @Value("${game.udp-port}") int port, @Value("${game.udp-address:127.0.0.1}") String address) {
        this.world = world;
        this.port = port;
        this.address = address;
    }

    @PostConstruct
    void start() throws InterruptedException {
        new Bootstrap().group(group).channel(NioDatagramChannel.class)
                .handler(new SimpleChannelInboundHandler<DatagramPacket>() {
                    @Override
                    protected void channelRead0(ChannelHandlerContext context, DatagramPacket packet) {
                        read(context.channel(), packet);
                    }
                })
                .bind(address, port).sync();
    }

    private void read(Channel channel, DatagramPacket packet) {
        int length = packet.content().readableBytes();
        if (length < 9 || length > 64) {
            return;
        }
        byte[] bytes = new byte[length];
        packet.content().readBytes(bytes);
        ByteBuffer in = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN);
        long key = in.getLong();
        Peer peer = new Peer(channel, packet.sender());
        switch (Protocol.read(in)) {
            case Protocol.Enter enter when enter.sessionKey() == key ->
                    world.enter(key, enter.heroId(), enter.version(), peer);
            case Protocol.ClientMessage message -> {
                world.follow(key, peer);
                world.receive(key, message);
            }
            case null -> { } // unreadable: ignored, anyone can send a UDP packet
        }
    }

    @PreDestroy
    void stop() {
        group.shutdownGracefully();
    }
}
