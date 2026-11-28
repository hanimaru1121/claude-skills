import { defineEpisode } from "../../lib/episode";
import narration from "./narration.json";
import timings from "./timings.json";
import { scenes } from "./scenes";

export default defineEpisode("ep01", narration, timings, scenes);
