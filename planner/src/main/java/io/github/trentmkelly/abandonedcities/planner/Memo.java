package io.github.trentmkelly.abandonedcities.planner;

import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Supplier;

/**
 * Remembers results. Everything planned is a pure function of its key, so forgetting an entry costs time but never
 * changes the world. When several threads want the same answer, one works it out and the others wait.
 *
 * <p>Working out one thing may ask other memos, but never in a circle, or two threads could wait for each other:
 * layouts ask plans, plans ask highways, highways ask cities, and cities ask nobody.
 */
public final class Memo<K, V> {

    private static final class Slot<V> {
        private boolean known;
        private V value;

        synchronized V get(Supplier<V> compute) {
            if (!known) {
                value = compute.get();
                known = true;
            }
            return value;
        }
    }

    private final ConcurrentHashMap<K, Slot<V>> slots = new ConcurrentHashMap<>();
    private final int limit;

    public Memo(int limit) {
        this.limit = limit;
    }

    /** Null results are remembered too. */
    public V get(K key, Supplier<V> compute) {
        Slot<V> slot = slots.get(key);
        if (slot == null) {
            if (slots.size() >= limit) {
                slots.clear();
            }
            slot = slots.computeIfAbsent(key, k -> new Slot<>());
        }
        return slot.get(compute);
    }
}
