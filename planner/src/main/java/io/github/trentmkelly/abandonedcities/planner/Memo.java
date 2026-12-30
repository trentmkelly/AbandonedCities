package io.github.trentmkelly.abandonedcities.planner;

import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Supplier;

/**
 * Remembers results. Everything planned is a pure function of its key, so forgetting an entry or computing one
 * twice on two threads costs time but never changes the world.
 */
final class Memo<K, V> {

    private final ConcurrentHashMap<K, Optional<V>> entries = new ConcurrentHashMap<>();
    private final int limit;

    Memo(int limit) {
        this.limit = limit;
    }

    /** Null results are remembered too. Not computeIfAbsent, because planning one thing often needs another. */
    V get(K key, Supplier<V> compute) {
        Optional<V> known = entries.get(key);
        if (known == null) {
            known = Optional.ofNullable(compute.get());
            if (entries.size() >= limit) {
                entries.clear();
            }
            entries.put(key, known);
        }
        return known.orElse(null);
    }
}
