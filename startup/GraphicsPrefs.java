package local.fnv.runtime;

import android.util.AtomicFile;
import java.io.File;
import java.io.FileNotFoundException;
import java.io.FileOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/** Edits the Windows INI without translating unrelated keys or comments. */
final class GraphicsPrefs {
    private final File save;
    private final AtomicFile prefs;
    private final boolean hasBom;
    private final String newline;
    private final List<String> lines;

    GraphicsPrefs(File game) throws IOException {
        save = new File(game, "port/save");
        prefs = new AtomicFile(new File(save, "Documents/My Games/FalloutNV/FalloutPrefs.ini"));
        String original = read(prefs);
        hasBom = original.startsWith("\u00ef\u00bb\u00bf");
        if (hasBom) original = original.substring(3);
        newline = original.contains("\r\n") || original.isEmpty() ? "\r\n" : "\n";
        lines = new ArrayList<>(Arrays.asList(original.split("\\r?\\n", -1)));
    }

    String get(String section, String key, String fallback) {
        int index = findKey(section, key);
        if (index < 0) return fallback;
        String line = lines.get(index);
        String value = line.substring(line.indexOf('=') + 1).trim();
        int comment = value.indexOf(';');
        return comment < 0 ? value : value.substring(0, comment).trim();
    }

    void put(String section, String key, String value) {
        int index = findKey(section, key);
        if (index >= 0) {
            String line = lines.get(index);
            int equals = line.indexOf('=');
            int comment = line.indexOf(';', equals + 1);
            String suffix = comment < 0 ? "" : " " + line.substring(comment);
            lines.set(index, line.substring(0, equals + 1) + value + suffix);
            return;
        }
        int start = findSection(section);
        if (start < 0) {
            if (!lines.get(lines.size() - 1).isEmpty()) lines.add("");
            lines.add("[" + section + "]");
            lines.add(key + "=" + value);
            return;
        }
        lines.add(start + 1, key + "=" + value);
    }

    void save(int width, int height) throws IOException {
        AtomicFile display = new AtomicFile(new File(save, "display.cfg"));
        int divisor = gcd(width, height);
        String aspect = (width / divisor) + " " + (height / divisor);
        if (!aspect.equals(read(display).trim())) write(display, aspect + "\n");

        String text = String.join(newline, lines);
        if (!text.endsWith(newline)) text += newline;
        write(prefs, (hasBom ? "\u00ef\u00bb\u00bf" : "") + text);
    }

    private int findSection(String section) {
        String header = "[" + section + "]";
        for (int i = 0; i < lines.size(); i++) {
            if (lines.get(i).trim().equalsIgnoreCase(header)) return i;
        }
        return -1;
    }

    private int findKey(String section, String key) {
        int start = findSection(section);
        if (start < 0) return -1;
        for (int i = start + 1; i < lines.size(); i++) {
            String line = lines.get(i).trim();
            if (line.startsWith("[")) break;
            int equals = line.indexOf('=');
            if (equals > 0 && line.substring(0, equals).trim().equalsIgnoreCase(key)) return i;
        }
        return -1;
    }

    private static int gcd(int left, int right) {
        while (right != 0) {
            int remainder = left % right;
            left = right;
            right = remainder;
        }
        return left;
    }

    private static String read(AtomicFile file) throws IOException {
        try {
            return new String(file.readFully(), StandardCharsets.ISO_8859_1);
        } catch (FileNotFoundException missing) {
            if (file.getBaseFile().exists()) throw missing;
            return "";
        }
    }

    private static void write(AtomicFile file, String text) throws IOException {
        File directory = file.getBaseFile().getParentFile();
        if (!directory.isDirectory() && !directory.mkdirs() && !directory.isDirectory())
            throw new IOException("No se pudo crear la carpeta de configuración.");
        FileOutputStream stream = file.startWrite();
        try {
            stream.write(text.getBytes(StandardCharsets.ISO_8859_1));
            file.finishWrite(stream);
        } catch (IOException failure) {
            file.failWrite(stream);
            throw failure;
        }
    }
}
