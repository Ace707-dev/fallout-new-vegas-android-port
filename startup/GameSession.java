package local.fnv.runtime;

import android.net.LocalServerSocket;
import java.io.Closeable;
import java.io.IOException;

// Both package IDs bind the same abstract socket. The kernel frees it on
// process death. No connection is accepted and no game data is transmitted.
final class GameSession implements Closeable {
    static final String BUSY = "New Vegas ya está abierto o no se pudo reservar la sesión. Cierra la otra versión antes de jugar.";
    private final LocalServerSocket reservation;

    GameSession() throws IOException {
        reservation = new LocalServerSocket("dev.ace707.fnv.game.session");
    }

    @Override public void close() {
        try {
            reservation.close();
        } catch (IOException error) {
            android.util.Log.w("NewVegas", "Session close failed", error);
        }
    }
}
