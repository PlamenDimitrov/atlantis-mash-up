package com.atlantismashup.server.game;

/** One way of reaching a phone. The rules never know whether it is UDP or TCP. */
interface GameConnection {

    /** Must never block: the world thread calls it. */
    void send(byte[] message);

    void close();

    String transport();
}
