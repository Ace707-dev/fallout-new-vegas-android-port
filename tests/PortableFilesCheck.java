package local.fnv.runtime;

import java.io.*;
import java.nio.file.Files;
import java.util.*;
import java.util.zip.*;

public final class PortableFilesCheck {
    public static void main(String[] args) throws Exception {
        if (!PortableFilesCheck.class.desiredAssertionStatus()) throw new AssertionError("Use -ea");
        File game = Files.createTempDirectory("fnv-documents").toFile();
        try {
            int total = 0;
            for (String folder : args) {
                File[] saves = new File(folder).listFiles(f -> f.getName().endsWith(".fos"));
                if (saves == null || saves.length == 0) throw new AssertionError("No .fos fixtures");
                for (File f : saves) {
                    byte[] bytes = Files.readAllBytes(f.toPath());
                    String name = PortableFiles.receive(game, f.getName(), new ByteArrayInputStream(bytes));
                    File dest = new File(PortableFiles.saves(game), name);
                    assert Arrays.equals(bytes, Files.readAllBytes(dest.toPath()));
                    total++;
                    if (total == 1) {
                        String conflict = PortableFiles.receive(game, name, new ByteArrayInputStream(bytes));
                        assert !conflict.equalsIgnoreCase(name);
                        String safe = PortableFiles.receive(game, "../../x.fos", new ByteArrayInputStream(bytes));
                        assert !safe.contains("/") && safe.startsWith("Save ");
                        for (int n : new int[]{0,11,128,4096}) {
                            try {
                                PortableFiles.receive(game, name, new ByteArrayInputStream(bytes,0,n));
                                throw new AssertionError("Truncated input accepted");
                            } catch (IOException expected) { }
                        }
                    }
                }
            }
            if (total > 0) assert PortableFiles.list(game).length == total + 2;
            File logs = new File(game, "port/diagnostics/crashes");
            Files.createDirectories(logs.toPath());
            Files.write(new File(logs, "crash-01.log").toPath(), new byte[]{1});
            Files.write(new File(logs, "ignore.fos").toPath(), new byte[]{2});
            ByteArrayOutputStream buf = new ByteArrayOutputStream();
            PortableFiles.diagnostics(game, buf, "version");
            try (ZipInputStream zip = new ZipInputStream(new ByteArrayInputStream(buf.toByteArray()))) {
                assert zip.getNextEntry().getName().equals("info.txt");
                assert zip.getNextEntry().getName().equals("crash-01.log");
                assert zip.getNextEntry() == null;
            }
            System.out.println("PASS diagnostic allowlist and " + total + " save round trips");
        } finally {
            try (java.util.stream.Stream<java.nio.file.Path> all = Files.walk(game.toPath())) {
                for (java.nio.file.Path p : all.sorted(Comparator.reverseOrder()).toArray(java.nio.file.Path[]::new))
                    Files.delete(p);
            }
        }
    }
}
