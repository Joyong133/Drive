package com.joyong.mouseonly;

import android.app.admin.DeviceAdminReceiver;
import android.content.Context;
import android.content.Intent;

/**
 * 기기 관리자로 등록된 앱은 삭제할 수 없다. 그 외의 관리 권한은 쓰지 않는다.
 * 관리자 해제 자체는 안드로이드가 항상 허용하므로 경고만 보여준다.
 */
public class AdminReceiver extends DeviceAdminReceiver {
    @Override
    public CharSequence onDisableRequested(Context context, Intent intent) {
        return LockTimer.isLocked(context) ? context.getString(R.string.admin_disable_warning) : null;
    }
}
