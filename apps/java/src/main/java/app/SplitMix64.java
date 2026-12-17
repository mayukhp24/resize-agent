package app;

/**
 * The random numbers every test app uses, the same in Java, Python and Go (SplitMix64, Steele et al., 2014). With the same
 * seed, all three make the same documents and sessions, so the same request gets the same answer in every language.
 */
final class SplitMix64 {
    private long state;

    SplitMix64(long seed) {
        state = seed;
    }

    long next() {
        long z = (state += 0x9E3779B97F4A7C15L);
        z = (z ^ (z >>> 30)) * 0xBF58476D1CE4E5B9L;
        z = (z ^ (z >>> 27)) * 0x94D049BB133111EBL;
        return z ^ (z >>> 31);
    }

    /** A number from 0 to n - 1: the remainder of the next number, read as unsigned (as Python and Go read it). */
    int below(long n) {
        return (int) Long.remainderUnsigned(next(), n);
    }
}
