import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");
Config.setPixelFormat("yuv420p"); // 어디서나 재생되는 형식
Config.setOverwriteOutput(true);
