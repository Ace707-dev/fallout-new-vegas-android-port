package local.fnv.runtime;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** File layout shared by the launcher and the import worker. */
final class GameFiles {
    static final String IMAGE = "FalloutNV.exe.unpacked.exe";
    private static final String IMAGE_SHA256 =
            "19406942e48724d797300c4ea6be9ac69a32f670b8c35db09279a2258422739f";
    private static final String[] ROOT = {IMAGE, "d3dx9_38.dll", "binkw32.dll",
            "libvorbis.dll", "libvorbisfile.dll", "Fallout_default.ini"};
    private static final String[] DATA = {"FalloutNV.esm", "Fallout - Meshes.bsa",
            "Fallout - Misc.bsa", "Fallout - Sound.bsa", "Fallout - Textures.bsa",
            "Fallout - Textures2.bsa", "Fallout - Voices1.bsa"};

    static List<String> missing(File game) {
        List<String> result = new ArrayList<>();
        for (String name : ROOT) check(game, name, result);
        for (String name : DATA) check(game, "Data/" + name, result);
        return result;
    }

    private static void check(File game, String name, List<String> result) {
        File file = new File(game, name);
        if (!file.isFile() || file.length() == 0) result.add(name);
    }

    static boolean safeName(String name) {
        return name != null && !name.isEmpty() && !name.startsWith(".")
                && name.indexOf('/') < 0 && name.indexOf('\\') < 0 && name.indexOf(0) < 0;
    }

    static String rootName(String name) {
        for (String known : ROOT) if (known.equalsIgnoreCase(name)) return known;
        return null;
    }

    static String dataName(String name) {
        for (String known : DATA) if (known.equalsIgnoreCase(name)) return known;
        return name;
    }

    static String individual(String name) {
        if (!safeName(name)) return null;
        if ("FalloutNV.exe".equalsIgnoreCase(name)) return IMAGE;
        String path = rootName(name);
        if (path != null) return path;
        String lower = name.toLowerCase(Locale.ROOT);
        if (lower.endsWith(".esm") || lower.endsWith(".esp") || lower.endsWith(".bsa")
                || lower.endsWith(".nam")) return "Data/" + dataName(name);
        return null;
    }

    interface Progress {
        void update(long bytes) throws IOException;
    }

    private static MessageDigest sha256() {
        try { return MessageDigest.getInstance("SHA-256"); }
        catch (NoSuchAlgorithmException impossible) { throw new AssertionError(impossible); }
    }

    static void verify(File game) throws IOException {
        List<String> absent = missing(game);
        if (!absent.isEmpty()) throw new IOException("Falta " + absent.get(0));
        for (String name : ROOT) checkFormat(new File(game, name), name);
        for (String name : DATA) checkFormat(new File(new File(game, "Data"), name), name);
        MessageDigest digest = sha256();
        try (InputStream in = new FileInputStream(new File(game, IMAGE))) {
            byte[] buffer = new byte[65536];
            int bytes;
            while ((bytes = in.read(buffer)) != -1) digest.update(buffer, 0, bytes);
        }
        StringBuilder hex = new StringBuilder();
        for (byte b : digest.digest()) hex.append(String.format(Locale.ROOT, "%02x", b & 255));
        if (!IMAGE_SHA256.equals(hex.toString())) throw new IOException("Ejecutable incompatible.");
    }

    private static void checkFormat(File file, String path) throws IOException {
        String name = path.toLowerCase(Locale.ROOT);
        String magic;
        if (name.endsWith(".bsa")) magic = "BSA\0";
        else if (name.endsWith(".esm") || name.endsWith(".esp")) magic = "TES4";
        else if (name.endsWith(".dll") && !path.startsWith("Data/")) magic = "MZ";
        else return;
        try (InputStream in = new FileInputStream(file)) {
            for (int i = 0; i < magic.length(); i++)
                if (in.read() != magic.charAt(i))
                    throw new IOException("Formato de archivo incorrecto. " + path);
        }
    }

    // Only one worker writes to this staging file. A process restart can reuse it.
    static void copy(File game, String path, InputStream in, long expected, byte[] buffer,
                     Progress progress) throws IOException {
        if (in == null) throw new IOException("No se pudo abrir " + path);
        if (rootName(path) == null && !path.startsWith("Data/"))
            throw new IOException("Destino desconocido.");
        for (String part : path.split("/", -1))
            if (!safeName(part)) throw new IOException("Ruta no válida.");
        File target = new File(game, path);
        File parent = target.getParentFile();
        if (!parent.isDirectory() && !parent.mkdirs() && !parent.isDirectory())
            throw new IOException("No se pudo crear la carpeta de " + path);
        File partial = new File(game, ".importing");
        MessageDigest digest = IMAGE.equals(path) ? sha256() : null;
        try {
            long count = 0;
            try (FileOutputStream out = new FileOutputStream(partial)) {
                if (expected > 0 && expected > game.getUsableSpace())
                    throw new IOException("Espacio insuficiente para " + path);
                int n;
                while ((n = in.read(buffer)) != -1) {
                    progress.update(count);
                    out.write(buffer, 0, n);
                    if (digest != null) digest.update(buffer, 0, n);
                    count += n;
                }
                if ((count == 0 && !path.startsWith("Data/")) || (expected >= 0 && count != expected))
                    throw new IOException("Archivo vacío o incompleto. " + path);
                out.getFD().sync();
            }
            checkFormat(partial, path);
            if (digest != null) {
                StringBuilder hex = new StringBuilder();
                for (byte b : digest.digest()) hex.append(String.format(Locale.ROOT, "%02x", b & 255));
                if (!IMAGE_SHA256.equals(hex.toString()))
                    throw new IOException("Ejecutable incompatible. Selecciona " + IMAGE
                            + " de la versión Steam 1.4.0.525 usada para compilar el port.");
            }
            progress.update(count);
            Files.move(partial.toPath(), target.toPath(), StandardCopyOption.ATOMIC_MOVE,
                    StandardCopyOption.REPLACE_EXISTING);
        } finally {
            if (partial.exists()) partial.delete();
        }
    }
}
