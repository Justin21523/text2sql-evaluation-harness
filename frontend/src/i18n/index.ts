import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import zhTW from './locales/zh-TW.json';
import enUS from './locales/en-US.json';

export const defaultLocale = 'zh-TW';

i18n.use(initReactI18next).init({
  resources: {
    'zh-TW': { translation: zhTW },
    'en-US': { translation: enUS }
  },
  lng: localStorage.getItem('locale') || defaultLocale,
  fallbackLng: defaultLocale,
  interpolation: { escapeValue: false }
});

export default i18n;
