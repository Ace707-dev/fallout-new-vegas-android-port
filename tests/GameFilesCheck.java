package local.fnv.runtime;

import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.nio.file.Files;
import java.util.Arrays;
import java.util.Comparator;
import java.util.stream.Stream;

// Run with assertions enabled. Optionally pass the matching unpacked executable.
public final class GameFilesCheck {
    private static final byte[] BUFFER = new byte[4096];

    private static void copy(File game, String name, byte[] data, long length, boolean cancel) throws IOException {
        GameFiles.copy(game, name, new ByteArrayInputStream(data), length, BUFFER, bytes -> {
            if (cancel && bytes > 0) throw new IOException("cancel");
        });
    }

    private static void reject(File game, String name, byte[] data, long length, boolean cancel) throws IOException {
        try {
            copy(game, name, data, length, cancel);
            throw new AssertionError("Unexpected import " + name);
        } catch (IOException expected) {
            assert !new File(game, ".importing").exists();
        }
    }

    public static void main(String[] args) throws Exception {
        File game = Files.createTempDirectory("fnv-import").toFile();
        try {
            assert "Data/FalloutNV.esm".equals(GameFiles.individual("FALLOUTNV.ESM"));
            assert "Data/Pack.bsa".equals(GameFiles.individual("Pack.bsa"));
            assert "libvorbis.dll".equals(GameFiles.individual("LIBVORBIS.DLL"));
            assert GameFiles.individual("../test.esm") == null;
            assert GameFiles.individual("Save.fos") == null;
            assert GameFiles.individual("FalloutPrefs.ini") == null;
            File saved = new File(game, "port/save/Saves/keep.fos");
            Files.createDirectories(saved.getParentFile().toPath());
            byte[] original = "unchanged".getBytes("UTF-8");
            Files.write(saved.toPath(), original);
            reject(game, "Data/../port/save/Saves/keep.fos", original, -1, false);
            reject(game, "port/save/Saves/keep.fos", original, -1, false);
            reject(game, GameFiles.IMAGE, original, -1, false);
            for (String path : GameFiles.missing(game)) {
                if (path.equals(GameFiles.IMAGE)) continue;
                String prefix = path.endsWith(".bsa") ? "BSA\0" : path.endsWith(".esm") ? "TES4" : "MZ";
                byte[] data = (prefix + "example").getBytes("UTF-8");
                copy(game, path, data, data.length, false);
            }
            assert GameFiles.missing(game).equals(Arrays.asList(GameFiles.IMAGE));
            String archive = "Data/FalloutNV.esm";
            File esm = new File(game, archive);
            byte[] before = Files.readAllBytes(esm.toPath());
            reject(game, archive, original, -1, false);
            reject(game, archive, before, before.length + 1, false);
            reject(game, archive, new byte[12000], -1, true);
            assert Arrays.equals(before, Files.readAllBytes(esm.toPath()));
            byte[] replacement = "TES4updated".getBytes("UTF-8");
            copy(game, archive, replacement, -1, false);
            assert Arrays.equals(replacement, Files.readAllBytes(esm.toPath()));
            assert Arrays.equals(original, Files.readAllBytes(saved.toPath()));
            if (args.length > 0) {
                File image = new File(args[0]);
                try (FileInputStream stream = new FileInputStream(image)) {
                    GameFiles.copy(game, GameFiles.IMAGE, stream, image.length(), BUFFER, n -> {});
                }
                assert GameFiles.missing(game).isEmpty();
                System.out.println("PASS matching executable and complete file checklist");
            }
            System.out.println("PASS partial imports, filename mapping, cancellation, replacement and save isolation");
        } finally {
            try (Stream<java.nio.file.Path> paths = Files.walk(game.toPath())) {
                paths.sorted(Comparator.reverseOrder()).forEach(p -> p.toFile().delete());
            }
        }
    }
}
