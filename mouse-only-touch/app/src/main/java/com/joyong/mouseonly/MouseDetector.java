package com.joyong.mouseonly;

import android.content.Context;
import android.hardware.usb.UsbDevice;
import android.hardware.usb.UsbManager;
import android.view.InputDevice;

final class MouseDetector {
    private MouseDetector() {}

    /** 연결된 블루투스 마우스를 돌려준다. 없으면 null. */
    static InputDevice findBluetoothMouse(Context context) {
        for (int id : InputDevice.getDeviceIds()) {
            InputDevice device = InputDevice.getDevice(id);
            if (device != null
                    && device.isEnabled()
                    && device.isExternal()
                    && !device.isVirtual()
                    && device.supportsSource(InputDevice.SOURCE_MOUSE)
                    && !isUsb(context, device)) {
                return device;
            }
        }
        return null;
    }

    /**
     * 입력 장치의 연결 방식을 알려주는 공개 API가 없으므로, 외장 장치 중
     * USB 목록에 있는 것을 빼고 남은 것을 블루투스로 본다.
     */
    private static boolean isUsb(Context context, InputDevice device) {
        UsbManager usb = context.getSystemService(UsbManager.class);
        if (usb == null) return false;
        for (UsbDevice u : usb.getDeviceList().values()) {
            if (u.getVendorId() == device.getVendorId()
                    && u.getProductId() == device.getProductId()) {
                return true;
            }
        }
        return false;
    }
}
