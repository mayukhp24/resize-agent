import com.sun.management.HotSpotDiagnosticMXBean;
import com.sun.management.OperatingSystemMXBean;
import java.lang.management.GarbageCollectorMXBean;
import java.lang.management.ManagementFactory;

/**
 * Small load for the SoftMaxHeapSize check. Not one of the study's test apps.
 * It keeps a fixed amount of data alive and creates garbage at a fixed rate, so the heap's size is decided by how
 * far the garbage collector lets it grow. Prints one CSV row per second with what the JVM sees and uses.
 * Usage: java HeapProbe <live MiB> <garbage MiB per second>
 */
public class HeapProbe {
    static final int BLOCK = 8 * 1024;
    static final int BLOCKS_PER_MIB = 1024 * 1024 / BLOCK;
    static final long MIB = 1024 * 1024;
    static volatile long peakUsed;

    public static void main(String[] args) throws Exception {
        int liveMib = Integer.parseInt(args[0]);
        int rateMib = Integer.parseInt(args[1]);

        Thread load = new Thread(() -> allocate(liveMib, rateMib), "load");
        load.setDaemon(true);
        load.start();

        Runtime rt = Runtime.getRuntime();
        var os = ManagementFactory.getPlatformMXBean(OperatingSystemMXBean.class);
        var flags = ManagementFactory.getPlatformMXBean(HotSpotDiagnosticMXBean.class);
        System.out.println("time,cpus,container_mib,xmx_mib,softmax_mib,heap_peak_mib,heap_committed_mib,gc_cycles");
        while (true) {
            Thread.sleep(1000);
            long cycles = 0;
            for (GarbageCollectorMXBean gc : ManagementFactory.getGarbageCollectorMXBeans())
                if (gc.getName().endsWith("Cycles")) cycles += gc.getCollectionCount();
            long peak = peakUsed;
            peakUsed = 0;
            System.out.printf("%s,%d,%d,%d,%d,%d,%d,%d%n",
                java.time.Instant.now().truncatedTo(java.time.temporal.ChronoUnit.SECONDS),
                rt.availableProcessors(), os.getTotalMemorySize() / MIB, rt.maxMemory() / MIB,
                Long.parseLong(flags.getVMOption("SoftMaxHeapSize").getValue()) / MIB,
                peak / MIB, rt.totalMemory() / MIB, cycles);
        }
    }

    /** Every 10 ms, allocate 1/100 of the rate. Each new block replaces the oldest one, which becomes garbage. */
    static void allocate(int liveMib, int rateMib) {
        Runtime rt = Runtime.getRuntime();
        byte[][] live = new byte[liveMib * BLOCKS_PER_MIB][];
        int perTick = rateMib * BLOCKS_PER_MIB / 100, next = 0;
        long deadline = System.nanoTime();
        while (true) {
            for (int i = 0; i < perTick; i++) {
                live[next] = new byte[BLOCK];
                next = (next + 1) % live.length;
            }
            peakUsed = Math.max(peakUsed, rt.totalMemory() - rt.freeMemory());
            deadline += 10_000_000;
            long wait = deadline - System.nanoTime();
            if (wait > 0) java.util.concurrent.locks.LockSupport.parkNanos(wait);
        }
    }
}
