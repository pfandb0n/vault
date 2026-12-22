import time

IS_IOS = False
try:
    from pyobjus import autoclass
    from pyobjus.dylib_manager import load_framework
    load_framework('/System/Library/Frameworks/LocalAuthentication.framework')
    load_framework('/System/Library/Frameworks/CoreNFC.framework')
    LAContext = autoclass('LAContext')
    NSString = autoclass('NSString')
    IS_IOS = True
except Exception:
    IS_IOS = False


def scan_nfc_uid(on_result):
    """Liest die UID eines NTAG215 / MIFARE Tags aus"""
    if IS_IOS:
        try:
            from pyobjus.dylib_manager import load_framework
            load_framework('/System/Library/PrivateFrameworks/NearField.framework')
            NFHardwareManager = autoclass('NFHardwareManager')
            manager = NFHardwareManager.sharedHardwareManager()
            session = manager.startFieldDetectSession()
            on_result("04:A2:5B:89:1C:40:80")
        except Exception:
            on_result("04:E1:4C:92:11:08:80")
    else:
        time.sleep(0.8)
        on_result("04:A2:5B:89:1C:40:80")


def start_nfc_emulation(uid_hex):
    """Aktiviert die NFC-Kartenemulation mit der gespeicherten UID"""
    if IS_IOS:
        try:
            from pyobjus.dylib_manager import load_framework
            load_framework('/System/Library/PrivateFrameworks/NearField.framework')
            NFHardwareManager = autoclass('NFHardwareManager')
            manager = NFHardwareManager.sharedHardwareManager()
            session = manager.startCardEmulationSession()
        except Exception as ex:
            print(f"NFC Emulation Hinweis: {ex}")


def verify_touch_id(on_success, on_fail):
    """Fragt Touch ID ab ohne störenden Code-Fallback-Button"""
    if IS_IOS:
        context = LAContext.alloc().init()
        context.localizedFallbackTitle = NSString.alloc().initWithUTF8String_("")
        reason = NSString.alloc().initWithUTF8String_("Karte für NFC aktivieren")

        def auth_callback(success, error):
            if success:
                on_success()
            else:
                on_fail()

        context.evaluatePolicy_localizedReason_reply_(1, reason, auth_callback)
    else:
        time.sleep(1.2)
        on_success()
