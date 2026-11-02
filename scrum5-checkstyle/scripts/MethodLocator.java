import com.sun.source.tree.AnnotationTree;
import com.sun.source.tree.ClassTree;
import com.sun.source.tree.CompilationUnitTree;
import com.sun.source.tree.MethodTree;
import com.sun.source.tree.Tree;
import com.sun.source.util.JavacTask;
import com.sun.source.util.SourcePositions;
import com.sun.source.util.TreePath;
import com.sun.source.util.TreePathScanner;
import com.sun.source.util.Trees;

import javax.tools.Diagnostic;
import javax.tools.DiagnosticCollector;
import javax.tools.JavaCompiler;
import javax.tools.JavaFileObject;
import javax.tools.StandardJavaFileManager;
import javax.tools.ToolProvider;
import java.io.IOException;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;

public class MethodLocator {
    public static void main(String[] args) throws Exception {
        JavaCompiler compiler = ToolProvider.getSystemJavaCompiler();
        if (compiler == null) {
            System.err.println("ERRO: compilador Java (JDK) nao encontrado.");
            System.exit(1);
        }

        DiagnosticCollector<JavaFileObject> diagnostics = new DiagnosticCollector<>();
        StandardJavaFileManager fileManager = compiler.getStandardFileManager(diagnostics, null, null);
        Iterable<? extends JavaFileObject> files = fileManager.getJavaFileObjectsFromStrings(Arrays.asList(args));
        JavacTask task = (JavacTask) compiler.getTask(
                null, fileManager, diagnostics, List.of("-proc:none"), null, files);
        Trees trees = Trees.instance(task);
        SourcePositions positions = trees.getSourcePositions();

        for (CompilationUnitTree unit : task.parse()) {
            String path = Paths.get(unit.getSourceFile().toUri()).toString();
            CharSequence source;
            try {
                source = unit.getSourceFile().getCharContent(true);
            } catch (IOException e) {
                System.err.println("READ_ERROR\t" + path + "\t" + e.getMessage());
                continue;
            }
            new TreePathScanner<Void, Void>() {
                @Override
                public Void visitMethod(MethodTree node, Void unused) {
                    Tree parent = getCurrentPath().getParentPath().getLeaf();
                    String kind;
                    String name;
                    if (node.getName().contentEquals("<init>")) {
                        kind = "constructor";
                        name = ((ClassTree) parent).getSimpleName().toString();
                    } else if (parent instanceof ClassTree
                            && parent.getKind() == Tree.Kind.ANNOTATION_TYPE) {
                        kind = "annotation-member";
                        name = node.getName().toString();
                    } else {
                        kind = "method";
                        name = node.getName().toString();
                    }
                    emit(path, unit, source, positions, node, kind, name, scopeName(getCurrentPath()));
                    return super.visitMethod(node, unused);
                }
            }.scan(unit, null);
        }

        for (Diagnostic<? extends JavaFileObject> diagnostic : diagnostics.getDiagnostics()) {
            System.err.println("DIAGNOSTIC\t" + diagnostic);
        }
    }

    private static String scopeName(TreePath methodPath) {
        List<String> names = new ArrayList<>();
        TreePath path = methodPath.getParentPath();
        while (path != null) {
            Tree leaf = path.getLeaf();
            if (leaf instanceof ClassTree) {
                String name = ((ClassTree) leaf).getSimpleName().toString();
                names.add(name.isEmpty() ? "<anonymous>" : name);
            }
            path = path.getParentPath();
        }
        Collections.reverse(names);
        return names.isEmpty() ? "-" : String.join(".", names);
    }

    private static void emit(String path, CompilationUnitTree unit, CharSequence source,
            SourcePositions positions, MethodTree node, String kind, String name, String scope) {
        long start = positions.getStartPosition(unit, node);
        long end = positions.getEndPosition(unit, node);
        if (start < 0 || end < 0) {
            return;
        }

        List<long[]> annotationRanges = new ArrayList<>();
        for (AnnotationTree annotation : node.getModifiers().getAnnotations()) {
            long annotationStart = positions.getStartPosition(unit, annotation);
            long annotationEnd = positions.getEndPosition(unit, annotation);
            if (annotationStart >= 0 && annotationEnd > annotationStart) {
                annotationRanges.add(new long[] { annotationStart, annotationEnd });
                if (annotationStart < start) {
                    start = annotationStart;
                }
            }
        }

        String signature;
        if ("annotation-member".equals(kind)) {
            signature = (node.getReturnType() == null ? "" : node.getReturnType() + " ")
                    + name + "()";
        } else {
            long signatureEnd = end;
            if (node.getBody() != null) {
                long bodyStart = positions.getStartPosition(unit, node.getBody());
                if (bodyStart >= start && bodyStart <= end) {
                    signatureEnd = bodyStart;
                }
            }
            signature = buildSignature(source, start, signatureEnd, annotationRanges);
            if (node.getBody() == null) {
                signature = signature.replaceFirst(";\\s*$", "").trim();
            }
        }

        int startLine = (int) unit.getLineMap().getLineNumber(start);
        int endLine = (int) unit.getLineMap().getLineNumber(end);
        System.out.println(path + "\t" + startLine + "\t" + endLine + "\t" + kind + "\t"
                + name + "\t" + scope + "\t" + signature);
    }

    private static String buildSignature(CharSequence source, long start, long end,
            List<long[]> annotationRanges) {
        annotationRanges.sort(Comparator.comparingLong(range -> range[0]));
        StringBuilder raw = new StringBuilder();
        int cursor = (int) start;
        int limit = (int) end;
        for (long[] range : annotationRanges) {
            int rangeStart = (int) Math.max(start, range[0]);
            int rangeEnd = (int) Math.min(limit, range[1]);
            if (rangeEnd <= cursor || rangeStart >= limit) {
                continue;
            }
            if (rangeStart > cursor) {
                raw.append(source, cursor, rangeStart);
            }
            cursor = Math.max(cursor, rangeEnd);
        }
        if (cursor < limit) {
            raw.append(source, cursor, limit);
        }
        return stripComments(raw.toString()).replaceAll("\\s+", " ").trim();
    }

    private static String stripComments(String text) {
        StringBuilder out = new StringBuilder(text.length());
        boolean lineComment = false;
        boolean blockComment = false;
        boolean string = false;
        boolean character = false;
        boolean escaped = false;
        for (int i = 0; i < text.length(); i++) {
            char c = text.charAt(i);
            char next = i + 1 < text.length() ? text.charAt(i + 1) : '\0';

            if (lineComment) {
                if (c == '\n') {
                    lineComment = false;
                    out.append('\n');
                }
                continue;
            }
            if (blockComment) {
                if (c == '*' && next == '/') {
                    blockComment = false;
                    i++;
                }
                continue;
            }
            if (string) {
                out.append(c);
                if (escaped) {
                    escaped = false;
                } else if (c == '\\') {
                    escaped = true;
                } else if (c == '"') {
                    string = false;
                }
                continue;
            }
            if (character) {
                out.append(c);
                if (escaped) {
                    escaped = false;
                } else if (c == '\\') {
                    escaped = true;
                } else if (c == '\'') {
                    character = false;
                }
                continue;
            }

            if (c == '/' && next == '/') {
                lineComment = true;
                i++;
            } else if (c == '/' && next == '*') {
                blockComment = true;
                i++;
            } else if (c == '"') {
                string = true;
                out.append(c);
            } else if (c == '\'') {
                character = true;
                out.append(c);
            } else {
                out.append(c);
            }
        }
        return out.toString();
    }
}
