package nonapi.io.github.classgraph.classpath;

import static org.assertj.core.api.Assertions.assertThat;

import java.io.File;
import java.io.IOException;
import java.net.URI;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import io.github.classgraph.ClassGraph;
import io.github.classgraph.ClassGraph.ClasspathElementURLFilter;
import io.github.classgraph.ScanResult;
import nonapi.io.github.classgraph.reflection.ReflectionUtils;
import nonapi.io.github.classgraph.scanspec.ScanSpec;
import nonapi.io.github.classgraph.utils.FastPathResolver;
import nonapi.io.github.classgraph.utils.FileUtils;

/** Tests for {@link ClasspathOrder}, which finds the unique ordered classpath elements. */
public class ClasspathOrderTest {
    /**
     * Create a directory containing a single file of the same name, to use as a classpath element.
     *
     * @param tempDir
     *            the temporary directory to create the directory in.
     * @param name
     *            the name of the directory, and the base name of the file in it.
     * @return the directory.
     * @throws IOException
     *             if the directory could not be created.
     */
    private static Path classpathElementDir(final Path tempDir, final String name) throws IOException {
        final Path dir = Files.createDirectory(tempDir.resolve(name));
        Files.write(dir.resolve(name + ".txt"), name.getBytes(StandardCharsets.UTF_8));
        return dir;
    }

    /**
     * An empty classpath entry is not added. It used to be resolved against the current directory before the
     * emptiness check was applied, which turned it into the current directory, and scanned the whole directory tree
     * below it.
     */
    @Test
    public void anEmptyClasspathEntryIsRejected() {
        final ScanSpec scanSpec = new ScanSpec();
        final ClasspathOrder classpathOrder = new ClasspathOrder(scanSpec, new ReflectionUtils());
        assertThat(classpathOrder.addClasspathEntry("", null, scanSpec, null)).isFalse();
        assertThat(classpathOrder.getOrder()).isEmpty();
    }

    /**
     * A classpath entry given as a {@link URI} whose path holds a character that a URI cannot hold unquoted is
     * still added once its package root suffix has been stripped. The suffix is stripped from the resolved path,
     * which is percent-decoded, so neither {@code new URI(path)} nor {@code new URI("file:" + path)} can parse it
     * back; the entry degrades to its path string, as a {@link java.io.File} entry does, rather than being
     * dropped. Every path on Windows holds such characters, since a backslash is one.
     *
     * @param tempDir
     *            the temporary directory to create the jarfile in.
     * @throws Exception
     *             if the jarfile could not be created.
     */
    @Test
    public void aUriEntryWhosePathNeedsQuotingIsNotDropped(@TempDir final Path tempDir) throws Exception {
        final Path dir = Files.createDirectory(tempDir.resolve("lib dir"));
        final Path jar = Files.write(dir.resolve("x.jar"), "x".getBytes(StandardCharsets.UTF_8));
        final ScanSpec scanSpec = new ScanSpec();
        final ClasspathOrder classpathOrder = new ClasspathOrder(scanSpec, new ReflectionUtils());
        classpathOrder.setPackageRootPrefixes(new String[] { "BOOT-INF/classes/" });

        final URI uri = new URI(jar.toUri() + "!/BOOT-INF/classes");
        assertThat(classpathOrder.addClasspathEntry(uri, null, scanSpec, null)).isTrue();
        assertThat(classpathOrder.getClasspathEntryUniqueResolvedPaths())
                .containsExactly(FastPathResolver.resolveFilePath(FileUtils.currDirPath(), jar.toString()));
        // The same jar without the package root suffix is now a duplicate, so the entry really was added under the
        // path the suffix was stripped from
        assertThat(classpathOrder.addClasspathEntry(jar, null, scanSpec, null)).isFalse();
    }

    /**
     * Every classpath element is offered to the URL filters, including the ones whose "file:" or "jar:file:" scheme
     * was stripped off when their path was resolved.
     */
    @Test
    public void classpathElementsAreFilteredByURL(@TempDir final Path tempDir) throws IOException {
        final Path dirA = classpathElementDir(tempDir, "a");
        final Path dirB = classpathElementDir(tempDir, "b");
        final List<URL> urls = new ArrayList<>();
        try (ScanResult scanResult = new ClassGraph().overrideClasspath(dirA.toString(), dirB.toString())
                .filterClasspathElementsByURL(new ClasspathElementURLFilter() {
                    @Override
                    public boolean includeClasspathElement(final URL classpathElementURL) {
                        urls.add(classpathElementURL);
                        return classpathElementURL.toString().endsWith("/b/");
                    }
                }).scan()) {
            assertThat(scanResult.getAllResources().getPaths()).containsExactly("b.txt");
        }
        assertThat(urls).extracting(URL::toString).containsExactly(dirA.toFile().toURI().toString(),
                dirB.toFile().toURI().toString());
    }

    /**
     * A classpath element added more than once is only recorded once, and the second attempt is reported as a
     * duplicate.
     */
    @Test
    public void aDuplicateClasspathEntryIsAddedOnlyOnce(@TempDir final Path tempDir) throws IOException {
        final Path dir = classpathElementDir(tempDir, "dup");
        final ScanSpec scanSpec = new ScanSpec();
        final ClasspathOrder classpathOrder = new ClasspathOrder(scanSpec, new ReflectionUtils());
        assertThat(classpathOrder.addClasspathEntry(dir.toString(), null, scanSpec, null)).isTrue();
        assertThat(classpathOrder.addClasspathEntry(dir.toString(), null, scanSpec, null)).isFalse();
        assertThat(classpathOrder.getOrder()).hasSize(1);
        assertThat(classpathOrder.getClasspathEntryUniqueResolvedPaths()).hasSize(1);
    }

    /**
     * A classpath element can be given as a {@link String}, {@link File}, {@link Path}, {@link URI} or
     * {@link URL}.
     */
    @Test
    public void everyClasspathEntryTypeIsAccepted(@TempDir final Path tempDir) throws Exception {
        final Path dir = classpathElementDir(tempDir, "types");
        assertClasspathEntryAdded(dir.toString());
        assertClasspathEntryAdded(dir.toFile());
        assertClasspathEntryAdded(dir);
        assertClasspathEntryAdded(dir.toUri());
        assertClasspathEntryAdded(dir.toUri().toURL());
    }

    private static void assertClasspathEntryAdded(final Object entry) {
        final ScanSpec scanSpec = new ScanSpec();
        final ClasspathOrder classpathOrder = new ClasspathOrder(scanSpec, new ReflectionUtils());
        assertThat(classpathOrder.addClasspathEntry(entry, null, scanSpec, null)).as("entry: %s", entry).isTrue();
        assertThat(classpathOrder.getOrder()).as("order for entry: %s", entry).hasSize(1);
    }

    /**
     * A wildcarded directory adds each of the entries directly below it, and only those entries.
     */
    @Test
    public void aWildcardedDirectoryAddsItsEntries(@TempDir final Path tempDir) throws IOException {
        final Path baseDir = Files.createDirectory(tempDir.resolve("wild"));
        classpathElementDir(baseDir, "one");
        classpathElementDir(baseDir, "two");
        final ScanSpec scanSpec = new ScanSpec();
        final ClasspathOrder classpathOrder = new ClasspathOrder(scanSpec, new ReflectionUtils());
        assertThat(classpathOrder.addClasspathEntry(baseDir.toString() + File.separator + "*", null, scanSpec,
                null)).isTrue();
        assertThat(classpathOrder.getOrder()).hasSize(2);
    }

    /**
     * A wildcarded directory that does not exist is rejected, and nothing is added to the classpath order.
     */
    @Test
    public void aWildcardedDirectoryThatDoesNotExistIsRejected(@TempDir final Path tempDir) {
        final Path missingDir = tempDir.resolve("missing");
        final ScanSpec scanSpec = new ScanSpec();
        final ClasspathOrder classpathOrder = new ClasspathOrder(scanSpec, new ReflectionUtils());
        assertThat(classpathOrder.addClasspathEntry(missingDir.toString() + File.separator + "*", null, scanSpec,
                null)).isFalse();
        assertThat(classpathOrder.getOrder()).isEmpty();
    }

    /**
     * A single asterisk is a wildcard for the entries directly below the current directory.
     */
    @Test
    public void aSingleAsteriskAddsTheCurrentDirectoryEntries() {
        final ScanSpec scanSpec = new ScanSpec();
        final ClasspathOrder classpathOrder = new ClasspathOrder(scanSpec, new ReflectionUtils());
        assertThat(classpathOrder.addClasspathEntry("*", null, scanSpec, null)).isTrue();
        assertThat(classpathOrder.getOrder()).isNotEmpty();
    }
}
