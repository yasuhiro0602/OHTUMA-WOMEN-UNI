import type { CapacitorConfig } from '@capacitor/cli';

// Otsuma native base, built fresh from the MIKATA flight checklist
// (2026-12-24) — NOT copied from another university's native dir.
// Values aligned with the device-proven Sophia config by the native audit
// (audit_native_vs_sophia.py); appId/appName/background are Otsuma's own.
// NOTE: appId 'com.otsuma.mikata' and appName are PROVISIONAL (undecided).
const config: CapacitorConfig = {
  appId: 'com.otsuma.mikata',
  appName: '大妻生のミカタ',
  webDir: 'www',
  // WebView background = Otsuma splash deep colour (#450c16, the same
  // colour the web critical-bg uses); without this the default background
  // flashes between the launch illustration and first web paint.
  // Theme colour (provisional, inherited from the web build): #9B1B30.
  backgroundColor: '#450c16',
  plugins: {
    // Splash hold: keep the native launch illustration up until the web
    // splash releases it (SplashScreen.hide in the web layer).
    // launchShowDuration must NOT be set to 0 — 0 disables the plugin hold
    // entirely (Kwansei master43 accident). Omit the key (default 500),
    // Sophia round47 form.
    SplashScreen: {
      launchAutoHide: false,
      backgroundColor: '#450c16',
      showSpinner: false,
    },
    // Native sign-in: the plugin only fetches the provider credential
    // natively; the app finishes sign-in with the Firebase JS SDK
    // (signInWithCredential) so web and native share one auth state.
    FirebaseAuthentication: {
      skipNativeAuth: true,
      providers: ['google.com', 'apple.com'],
    },
    // CapacitorHttp global patch INTENTIONALLY NOT ENABLED: enabling it
    // turns on a global fetch/XHR patch that broke Firebase Auth
    // signInWithCredential (Komazawa build 11). Direct plugin-API calls
    // need no config entry. Do not re-add this block.
  },
};

export default config;
