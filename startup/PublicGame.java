package local.fnv.runtime;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.Settings;
import java.io.File;
import java.io.IOException;

final class PublicGame {
    static File root() {
        return new File(Environment.getExternalStorageDirectory(), "New Vegas");
    }

    static boolean allowed(Activity activity) {
        return Build.VERSION.SDK_INT >= 30 ? Environment.isExternalStorageManager()
                : activity.checkSelfPermission(android.Manifest.permission.WRITE_EXTERNAL_STORAGE)
                    == android.content.pm.PackageManager.PERMISSION_GRANTED;
    }

    static boolean ready(Activity activity) {
        if (!allowed(activity)) return false;
        try {
            File dir = root();
            if ((!dir.isDirectory() && !dir.mkdirs()) || !dir.canRead() || !dir.canWrite()) return false;
            File marker = new File(dir, ".nomedia");
            return marker.isFile() || marker.createNewFile() || marker.isFile();
        } catch (SecurityException | IOException e) {
            return false;
        }
    }

    static void request(Activity activity) {
        if (Build.VERSION.SDK_INT < 30) {
            activity.requestPermissions(new String[]{android.Manifest.permission.WRITE_EXTERNAL_STORAGE}, 780);
            return;
        }
        try {
            activity.startActivity(new Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION,
                    Uri.parse("package:" + activity.getPackageName())));
        } catch (android.content.ActivityNotFoundException e) {
            activity.startActivity(new Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION));
        }
    }
}
