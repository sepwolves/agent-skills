import { Config } from '@remotion/cli/config';

Config.setVideoImageFormat('jpeg');
Config.setChromiumOpenGlRenderer('angle');
Config.setPixelFormat('yuv420p');

Config.overridePuppeteerConfig((current) => ({
  ...current,
  args: [
    ...(current.args ?? []),
    '--no-sandbox',
    '--disable-setuid-sandbox',
    '--disable-web-security',
  ],
}));
