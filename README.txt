APK বানানোর ধাপ (সব ফোন থেকেই করা যাবে)

1) GitHub এ নতুন repository বানান (Public বা Private)।
2) এই জিপ থেকে সব ফাইল (build.yml বাদে) repository-র মূল জায়গায় upload করুন:
   index.html, icon.png, package.json, capacitor.config.json,
   native-shim.js, prepare.py, make_icons.py, MainActivity.java, PrintPlugin.java
3) Add file > Create new file চাপুন। ফাইলের নামের ঘরে লিখুন:
   .github/workflows/build.yml
   (স্ল্যাশ / লিখলেই ফোল্ডার হয়ে যাবে)। তারপর এই জিপের build.yml ফাইলের সব লেখা কপি করে বসিয়ে Commit করুন।
4) Actions ট্যাবে যান, "Build APK" চলবে (৫-১০ মিনিট)। সবুজ টিক এলে
   Releases থেকে Rangpur-Report-Center.apk ডাউনলোড করে ইনস্টল করুন।
