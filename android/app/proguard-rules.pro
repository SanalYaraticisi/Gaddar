# hev-socks5-tunnel finds this class by name in JNI_OnLoad and registers its
# natives on it; renaming or removing either breaks the tunnel.
-keep class com.gaddar.app.Tun2Socks {
    *;
}
-keepclasseswithmembernames,includedescriptorclasses class * {
    native <methods>;
}
