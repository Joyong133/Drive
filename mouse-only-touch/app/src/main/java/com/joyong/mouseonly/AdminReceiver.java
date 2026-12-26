package com.joyong.mouseonly;

import android.app.admin.DeviceAdminReceiver;

/** 기기 관리자로 등록된 앱은 삭제할 수 없다. 그 외의 관리 권한은 쓰지 않는다. */
public class AdminReceiver extends DeviceAdminReceiver {}
