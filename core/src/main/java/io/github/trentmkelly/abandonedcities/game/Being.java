package io.github.trentmkelly.abandonedcities.game;

/** Somebody alive in a {@link World}. */
public interface Being {

    double x();

    double y();

    double z();

    /** Whether they are still there, and can be touched at all. */
    boolean isPresent();

    /** The block they stand on or are right above: x, y and z. */
    int[] ground();

    boolean isOnGround();

    boolean isFlying();

    /** Whether nothing would be in their way if they were this much further. */
    boolean fits(double dx, double dy, double dz);

    void moveTo(double x, double y, double z);

    void push(double dx, double dy, double dz);

    void hurtByLightning(float damage);

    void ignite(int ticks);

    /** Makes them forget whoever they were angry at. */
    void calm();

    void give(Effect effect, int ticks, int level, boolean bubbles);

    enum Effect {
        REGENERATION("regeneration"), STRENGTH("strength"), SPEED("speed"), HASTE("haste"), SLOW_FALLING("slow_falling");

        public final String id;

        Effect(String id) {
            this.id = id;
        }
    }
}
