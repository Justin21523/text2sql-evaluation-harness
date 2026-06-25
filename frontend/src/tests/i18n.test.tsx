import { describe, expect, it } from 'vitest';
import zhTW from '../i18n/locales/zh-TW.json';
import enUS from '../i18n/locales/en-US.json';

describe('i18n resources', () => {
  it('contains required navigation keys in both locales', () => {
    expect(zhTW['navigation.overview']).toBeTruthy();
    expect(enUS['navigation.overview']).toBeTruthy();
    expect(zhTW['sql.validationPassed']).toBeTruthy();
    expect(enUS['sql.validationPassed']).toBeTruthy();
    expect(zhTW['analytics.matrixHeatmap']).toBeTruthy();
    expect(enUS['analytics.matrixHeatmap']).toBeTruthy();
    expect(zhTW['navigation.errorTaxonomy']).toBeTruthy();
    expect(enUS['navigation.errorTaxonomy']).toBeTruthy();
    expect(zhTW['navigation.reportBuilder']).toBeTruthy();
    expect(enUS['navigation.reportBuilder']).toBeTruthy();
    expect(zhTW['navigation.modelObservability']).toBeTruthy();
    expect(enUS['navigation.modelObservability']).toBeTruthy();
  });
});
