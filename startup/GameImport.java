package local.fnv.runtime;

import android.content.ClipData;
import android.content.ContentResolver;
import android.content.Intent;
import android.database.Cursor;
import android.net.Uri;
import android.os.SystemClock;
import android.provider.DocumentsContract;
import android.provider.DocumentsContract.Document;
import android.provider.OpenableColumns;
import java.io.File;
import java.io.IOException;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/** Copies SAF documents into regular files for the native runtime. Holds no Activity. */
final class GameImport implements Runnable {
    private final ContentResolver resolver;
    private final File game;
    private final boolean folder;
    private final List<Uri> selected = new ArrayList<>();
    private final List<Entry> files = new ArrayList<>();
    private final Set<String> paths = new HashSet<>();
    private final Set<String> visited = new HashSet<>();
    private int ignored;
    private Entry alternateImage;
    private long lastUpdate;
    volatile boolean cancelled;
    volatile boolean done;
    volatile int percent = -1;
    volatile String message = "Revisando archivos…";

    private static final class Entry {
        final Uri uri;
        final String name;
        final long size;
        final boolean directory;

        Entry(Uri uri, String name, long size, boolean directory) {
            this.uri = uri;
            this.name = name;
            this.size = size;
            this.directory = directory;
        }
    }

    GameImport(ContentResolver resolver, File game, Intent data, boolean folder) {
        this.resolver = resolver;
        this.game = game;
        this.folder = folder;
        ClipData clip = data.getClipData();
        if (!folder && clip != null) {
            for (int i = 0; i < clip.getItemCount(); i++) selected.add(clip.getItemAt(i).getUri());
        } else if (data.getData() != null) selected.add(data.getData());
    }

    private void check() throws IOException {
        if (cancelled) throw new IOException("Importación cancelada. Se conservaron los archivos completos.");
    }

    private void add(Entry e, String path) throws IOException {
        if (path == null) { ignored++; return; }
        if (!paths.add(path.toLowerCase(Locale.ROOT)))
            throw new IOException("Hay dos archivos con el mismo nombre. " + path);
        files.add(new Entry(e.uri, path, e.size, false));
    }

    private void document(Uri uri) throws IOException {
        String[] cols = {OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE};
        try (Cursor c = resolver.query(uri, cols, null, null, null)) {
            if (c == null || !c.moveToFirst()) throw new IOException("No se pudo leer la selección.");
            String name = c.getString(c.getColumnIndexOrThrow(OpenableColumns.DISPLAY_NAME));
            Entry file = new Entry(uri, name, size(c), false);
            if ("FalloutNV.exe".equalsIgnoreCase(name)) alternateImage = file;
            else add(file, GameFiles.individual(name));
        }
    }

    private long size(Cursor cursor) {
        int index = cursor.getColumnIndex(OpenableColumns.SIZE);
        return index < 0 || cursor.isNull(index) ? -1 : cursor.getLong(index);
    }

    private List<Entry> children(Uri tree, String id) throws IOException {
        if (!visited.add(id)) throw new IOException("La carpeta contiene un enlace circular.");
        Uri uri = DocumentsContract.buildChildDocumentsUriUsingTree(tree, id);
        String[] cols = {Document.COLUMN_DOCUMENT_ID, Document.COLUMN_DISPLAY_NAME,
                Document.COLUMN_SIZE, Document.COLUMN_MIME_TYPE};
        List<Entry> entries = new ArrayList<>();
        try (Cursor c = resolver.query(uri, cols, null, null, null)) {
            if (c == null) throw new IOException("No se puede leer la carpeta elegida.");
            while (c.moveToNext()) {
                check();
                String name = c.getString(c.getColumnIndexOrThrow(Document.COLUMN_DISPLAY_NAME));
                if (!GameFiles.safeName(name)) continue;
                String childId = c.getString(c.getColumnIndexOrThrow(Document.COLUMN_DOCUMENT_ID));
                Uri child = DocumentsContract.buildDocumentUriUsingTree(tree, childId);
                entries.add(new Entry(child, name, size(c), Document.MIME_TYPE_DIR.equals(
                        c.getString(c.getColumnIndexOrThrow(Document.COLUMN_MIME_TYPE)))));
            }
        }
        return entries;
    }

    private void dataFiles(Uri tree, List<Entry> entries, String prefix, int depth) throws IOException {
        if (depth > 64) throw new IOException("Demasiadas subcarpetas en Data.");
        for (Entry e : entries) {
            check();
            if (e.directory) {
                dataFiles(tree, children(tree, DocumentsContract.getDocumentId(e.uri)),
                        prefix + e.name + "/", depth + 1);
            } else add(e, prefix + (depth == 0 ? GameFiles.dataName(e.name) : e.name));
        }
    }

    private void scan(Uri tree) throws IOException {
        List<Entry> entries = children(tree, DocumentsContract.getTreeDocumentId(tree));
        boolean dataOnly = false;
        Entry data = null;
        for (Entry e : entries) {
            if (e.directory && "Data".equalsIgnoreCase(e.name)) data = e;
            if (!e.directory && "FalloutNV.esm".equalsIgnoreCase(e.name)) dataOnly = true;
        }
        if (dataOnly && data == null) {
            dataFiles(tree, entries, "Data/", 0);
            return;
        }
        for (Entry e : entries) {
            if (e.directory) continue;
            String path = GameFiles.rootName(e.name);
            if (path != null) add(e, path);
        }
        if (data != null)
            dataFiles(tree, children(tree, DocumentsContract.getDocumentId(data.uri)), "Data/", 0);
    }

    private void progress(int index, Entry e, long bytes) throws IOException {
        check();
        long now = SystemClock.uptimeMillis();
        if (bytes != 0 && now - lastUpdate < 200) return;
        lastUpdate = now;
        String fraction = e.size > 0 ? " · " + (100 * bytes / e.size) + " %" : "";
        message = (index + 1) + " de " + files.size() + " · " + e.name + fraction;
        percent = (int) (100.0 * (index + (e.size > 0 ? (double) bytes / e.size : 0)) / files.size());
    }

    @Override public void run() {
        try {
            for (Uri uri : selected) {
                check();
                if (uri == null || !"content".equals(uri.getScheme()))
                    throw new IOException("Elige los archivos desde el selector de Android.");
                if (folder) scan(uri);
                else document(uri);
            }
            if (alternateImage != null) {
                if (paths.contains(GameFiles.IMAGE.toLowerCase(Locale.ROOT))) ignored++;
                else add(alternateImage, GameFiles.IMAGE);
            }
            if (files.isEmpty()) throw new IOException(folder
                    ? "Selecciona la carpeta de New Vegas que contiene Data, o Data con FalloutNV.esm."
                    : "Selecciona el ejecutable compatible, las DLL, Fallout_default.ini o los archivos de Data.");
            byte[] buffer = new byte[256 * 1024];
            int copied = 0;
            for (int i = 0; i < files.size(); i++) {
                check();
                final int index = i;
                Entry e = files.get(i);
                File existing = new File(game, e.name);
                // Resume large folder transfers. Picking a file explicitly always replaces it.
                if (folder && e.name.startsWith("Data/") && e.size > 0
                        && existing.isFile() && existing.length() == e.size) continue;
                progress(index, e, 0);
                try (InputStream in = resolver.openInputStream(e.uri)) {
                    GameFiles.copy(game, e.name, in, e.size, buffer, bytes -> progress(index, e, bytes));
                }
                copied++;
            }
            message = "Importación completa. Copiados " + copied + " · Ya presentes " + (files.size() - copied)
                    + (ignored == 0 ? "" : " · Omitidos " + ignored);
        } catch (SecurityException error) {
            message = "Android no permitió leer la selección. Vuelve a elegirla desde Archivos.";
        } catch (IOException | RuntimeException error) {
            message = error.getMessage() == null ? "No se pudo importar la selección." : error.getMessage();
        } finally {
            done = true;
        }
    }
}
