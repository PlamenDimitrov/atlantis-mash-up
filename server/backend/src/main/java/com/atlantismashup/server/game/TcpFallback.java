package com.atlantismashup.server.game;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.socket.BinaryMessage;
import org.springframework.web.socket.CloseStatus;
import org.springframework.web.socket.WebSocketSession;
import org.springframework.web.socket.config.annotation.EnableWebSocket;
import org.springframework.web.socket.config.annotation.WebSocketConfigurer;
import org.springframework.web.socket.config.annotation.WebSocketHandlerRegistry;
import org.springframework.web.socket.handler.BinaryWebSocketHandler;

/** The same messages over a WebSocket, for networks that block UDP. */
@Configuration
@EnableWebSocket
class TcpFallback implements WebSocketConfigurer {

    private final World world;

    TcpFallback(World world) {
        this.world = world;
    }

    @Override
    public void registerWebSocketHandlers(WebSocketHandlerRegistry registry) {
        registry.addHandler(new Handler(), "/game/ws");
    }

    /** One sender thread per connection keeps the order and never makes the world wait. */
    private static final class Socket implements GameConnection {
        private final WebSocketSession session;
        private final ExecutorService sender = Executors.newSingleThreadExecutor(Thread.ofVirtual().factory());
        private volatile long key;
        private volatile boolean entered;

        Socket(WebSocketSession session) {
            this.session = session;
        }

        @Override
        public void send(byte[] message) {
            if (!sender.isShutdown()) {
                sender.execute(() -> {
                    try {
                        session.sendMessage(new BinaryMessage(message));
                    } catch (IOException | IllegalStateException e) {
                        close();
                    }
                });
            }
        }

        @Override
        public void close() {
            if (!sender.isShutdown()) {
                sender.execute(() -> {
                    try {
                        session.close();
                    } catch (IOException e) {
                        // already gone
                    }
                });
                sender.shutdown();
            }
        }

        @Override
        public String transport() {
            return "TCP";
        }
    }

    private final class Handler extends BinaryWebSocketHandler {
        @Override
        public void afterConnectionEstablished(WebSocketSession session) {
            session.getAttributes().put("socket", new Socket(session));
        }

        @Override
        protected void handleBinaryMessage(WebSocketSession session, BinaryMessage message) {
            Socket socket = (Socket) session.getAttributes().get("socket");
            ByteBuffer in = message.getPayload();
            Protocol.ClientMessage read = Protocol.read(in);
            if (read instanceof Protocol.Enter enter) {
                socket.key = enter.sessionKey();
                socket.entered = true;
                world.enter(socket.key, enter.heroId(), enter.version(), socket);
            } else if (read != null && socket.entered) {
                world.receive(socket.key, read);
            } else {
                socket.close(); // TCP data really comes from this client: unreadable means drop
            }
        }

        @Override
        public void afterConnectionClosed(WebSocketSession session, CloseStatus status) {
            // The hero stays until the timeout, so a dropped line can reconnect.
            Socket socket = (Socket) session.getAttributes().get("socket");
            socket.sender.shutdown();
        }
    }
}
