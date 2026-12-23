package local.fnv.runtime;

import java.io.*;
import java.nio.file.Files;
import java.util.*;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

/** Game-independent document I/O. Never extract archives or overwrite a save. */
final class PortableFiles {
    static File saves(File game) {
        return new File(game, "port/save/Documents/My Games/FalloutNV/Saves");
    }

    static File[] list(File game) {
        File[] files = saves(game).listFiles(f -> f.isFile() && !Files.isSymbolicLink(f.toPath())
                && GameFiles.safeName(f.getName()) && f.getName().toLowerCase(Locale.ROOT).endsWith(".fos"));
        if (files == null) return new File[0];
        Arrays.sort(files, (a,b) -> Long.compare(b.lastModified(), a.lastModified()));
        return files;
    }

    static void copy(InputStream in, OutputStream out, long limit) throws IOException {
        if (in == null || out == null) throw new IOException("Documento no disponible.");
        byte[] buffer = new byte[65536];
        int n;
        while ((n = in.read(buffer)) != -1) {
            if ((limit -= n) < 0) throw new IOException("Archivo demasiado grande.");
            out.write(buffer, 0, n);
        }
    }

    private static long word(RandomAccessFile f, long pos) throws IOException {
        f.seek(pos);
        return Integer.reverseBytes(f.readInt()) & 0xffffffffL;
    }

    static long validate(File save) throws IOException {
        try (RandomAccessFile f = new RandomAccessFile(save, "r")) {
            byte[] magic = new byte[11];
            f.readFully(magic);
            long header = word(f, 11), width = word(f, 85), height = word(f, 90);
            if (!"FO3SAVEGAME".equals(new String(magic, "US-ASCII")) || word(f, 15) != 48 ||
                    header < 85 || width < 1 || height < 1 || width > 16384 || height > 16384)
                throw new IOException("Cabecera de New Vegas inválida.");
            long table = 15 + header + 3 * width * height;
            long end = table + 5 + word(f, table + 1);
            if (end + 16 >= f.length()) throw new IOException("Partida incompleta.");
            f.seek(table + 5);
            int count = f.readUnsignedByte();
            if (count == 0 || f.read() != '|') throw new IOException("Faltan los datos de contenido.");
            for (int i = 0; i < count; i++) {
                int len = f.readUnsignedByte() | (f.readUnsignedByte() << 8);
                if (len == 0 || f.read() != '|' || f.getFilePointer() + len >= end)
                    throw new IOException("Lista de contenido inválida.");
                byte[] name = new byte[len];
                f.readFully(name);
                if (f.read() != '|' || (i == 0 && !"FalloutNV.esm".equalsIgnoreCase(new String(name,"US-ASCII"))))
                    throw new IOException("Partida incompatible.");
            }
            if (f.getFilePointer() != end) throw new IOException("Tabla de contenido incompleta.");
            return word(f, 95);
        }
    }

    static synchronized String receive(File game, String name, InputStream in) throws IOException {
        File dir = saves(game);
        Files.createDirectories(dir.toPath());
        File tmp = File.createTempFile(".incoming-", ".tmp", dir);
        try {
            try (FileOutputStream out = new FileOutputStream(tmp)) {
                copy(in, out, 128L << 20);
                out.getFD().sync();
            }
            long slot = validate(tmp);
            String stem = "Save " + slot + "   Importada";
            if (name != null && name.length() <= 150 &&
                    name.matches("(?i)Save +" + slot + " +[^\\\\/:*?\"<>|\\p{Cntrl}]+\\.fos"))
                stem = name.substring(0, name.length()-4);
            Set<String> names = new TreeSet<>(String.CASE_INSENSITIVE_ORDER);
            for (File existing : list(game)) names.add(existing.getName());
            String dest = stem + ".fos";
            for (int n = 2; names.contains(dest); n++) dest = stem + " (" + n + ").fos";
            Files.move(tmp.toPath(), new File(dir, dest).toPath());
            return dest;
        } finally {
            Files.deleteIfExists(tmp.toPath());
        }
    }

    static void diagnostics(File game, OutputStream stream, String info) throws IOException {
        if (stream == null) throw new IOException("No se pudo crear el informe.");
        try (ZipOutputStream zip = new ZipOutputStream(stream)) {
            zip.putNextEntry(new ZipEntry("info.txt"));
            zip.write(info.getBytes("UTF-8"));
            zip.closeEntry();
            File port = new File(game, "port");
            List<File> logs = new ArrayList<>();
            logs.add(new File(port, "log.txt"));
            logs.add(new File(port, "log.previous.txt"));
            File[] crashes = new File(port, "diagnostics/crashes").listFiles();
            if (crashes != null) for (File f : crashes)
                if (f.getName().matches("crash-[0-9]{2}\\.log")) logs.add(f);
            for (File f : logs) {
                if (!f.isFile() || Files.isSymbolicLink(f.toPath())) continue;
                zip.putNextEntry(new ZipEntry(f.getName()));
                try (FileInputStream in = new FileInputStream(f)) {
                    in.getChannel().position(Math.max(0, f.length() - (2L << 20)));
                    copy(in, zip, 4L << 20);
                }
                zip.closeEntry();
            }
        }
    }
}
