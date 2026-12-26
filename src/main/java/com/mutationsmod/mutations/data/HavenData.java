package com.mutationsmod.mutations.data;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.HashMap;
import java.util.Map;

/**
 * One player's standing in the Haven.
 *
 * @param quest    the Elder's current job for them, or -1
 * @param progress how much of it is done (for jobs that count kills)
 * @param done     how many jobs they've finished
 * @param times    when they last used the healer, trainer and so on (game time)
 */
public record HavenData(int quest, int progress, int done, Map<String, Long> times) {
    public static final HavenData EMPTY = new HavenData(-1, 0, 0, Map.of());

    public static final MapCodec<HavenData> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
            Codec.INT.optionalFieldOf("quest", -1).forGetter(HavenData::quest),
            Codec.INT.optionalFieldOf("progress", 0).forGetter(HavenData::progress),
            Codec.INT.optionalFieldOf("done", 0).forGetter(HavenData::done),
            Codec.unboundedMap(Codec.STRING, Codec.LONG).optionalFieldOf("times", Map.of()).forGetter(HavenData::times)
    ).apply(i, HavenData::new));

    public HavenData withQuest(int q, int p) { return new HavenData(q, p, done, times); }
    public HavenData finished() { return new HavenData(-1, 0, done + 1, times); }

    /** True if {@code key} hasn't been used in the last {@code ticks}. */
    public boolean ready(String key, long now, long ticks) {
        Long t = times.get(key);
        return t == null || now - t >= ticks || now < t;
    }

    public HavenData used(String key, long now) {
        Map<String, Long> m = new HashMap<>(times);
        m.put(key, now);
        return new HavenData(quest, progress, done, Map.copyOf(m));
    }
}
