/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_URL: string;
  readonly VITE_APP_NAME: string;
  readonly VITE_APP_VERSION: string;
  readonly VITE_ENABLE_ANALYTICS: string;
  readonly VITE_ENABLE_NOTIFICATIONS: string;
  readonly VITE_DEFAULT_LANGUAGE: string;
  readonly VITE_CURRENCY: string;
  readonly VITE_MAX_UPLOAD_SIZE: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
