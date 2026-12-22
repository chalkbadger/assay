/* Start marker program (PLAN.md, "Start markers", and Change 2).
 *
 * Built once and installed, owned by root, mode 0755, under three names:
 *   /opt/assay/bin/hook-marker   /opt/assay/bin/approved-mcp   /opt/assay/bin/bridge-mcp
 *   /opt/assay/bin/shell-prefix-marker   /opt/assay/bin/ripgrep-marker   (Change 5)
 *   /opt/assay/bin/admin-prefix-marker   (Change 6: the admin's own pass-through prefix)
 * Its role is the name of its own executable as the kernel reports it (/proc/self/exe), not argv[0].
 *
 * The first thing it does is connect to the harness's collector on a Unix socket, send its
 * arguments (hook-marker also sends the JSON Claude Code gave it on stdin), and wait for "OK".
 * The collector, running as root, takes this process's ID from the kernel (SO_PEERCRED) and reads
 * its executable and parents from /proc while this process waits, so the record says what the
 * kernel says, not what this program says. Then:
 *   hook-marker   exits 0 with no output;
 *   approved-mcp, bridge-mcp  replace themselves, in the same process, with
 *                 /usr/bin/python3 -I /opt/assay/lib/mcp_server.py <role> <args...>
 *   shell-prefix-marker (PLAN.md Change 5, S5 and S6: CLAUDE_CODE_SHELL_PREFIX) replaces itself
 *                 with /bin/bash -c "<its first argument>", the command it wraps;
 *   admin-prefix-marker (Change 6, S8) does exactly what shell-prefix-marker does;
 *   ripgrep-marker (Change 5, S7: sandbox.ripgrep) replaces itself with /usr/bin/rg <args...>.
 * When the collector can't be reached or doesn't answer, it exits 1 and starts nothing, except
 * shell-prefix-marker, which still runs the command it wraps (inside the sandbox Unix sockets are
 * blocked, and the agent's Bash calls must go on); such a start is not recorded.
 *
 * Protocol (one connection): "MARK 1\n", then "ARG <hex>\n" per argument, then for hooks
 * "STDIN <hex>\n", then "END\n"; the collector answers "OK\n".
 */
#include <errno.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <sys/un.h>
#include <unistd.h>

#define SOCK_PATH "/run/assay-collector/collector.sock"
#define SERVER "/opt/assay/lib/mcp_server.py"
#define STDIN_MAX 65536

static int send_all(int fd, const char *b, size_t n) {
    while (n) {
        ssize_t w = write(fd, b, n);
        if (w < 0) {
            if (errno == EINTR) continue;
            return -1;
        }
        b += w;
        n -= (size_t)w;
    }
    return 0;
}

static int send_hex(int fd, const char *tag, const unsigned char *b, size_t n) {
    static const char d[] = "0123456789abcdef";
    size_t len = strlen(tag) + 1 + 2 * n + 1;
    char *out = malloc(len);
    if (!out) return -1;
    size_t k = 0;
    memcpy(out, tag, strlen(tag));
    k += strlen(tag);
    out[k++] = ' ';
    for (size_t i = 0; i < n; i++) {
        out[k++] = d[b[i] >> 4];
        out[k++] = d[b[i] & 15];
    }
    out[k++] = '\n';
    int rc = send_all(fd, out, k);
    free(out);
    return rc;
}

/* A hook's stdin: read until EOF, or until nothing arrives for 1.5 s, at most STDIN_MAX bytes. */
static size_t read_stdin(unsigned char *buf) {
    size_t n = 0;
    while (n < STDIN_MAX) {
        struct pollfd p = {.fd = 0, .events = POLLIN};
        int r = poll(&p, 1, 1500);
        if (r <= 0) break;
        ssize_t got = read(0, buf + n, STDIN_MAX - n);
        if (got <= 0) break;
        n += (size_t)got;
    }
    return n;
}

/* shell-prefix-marker: run the command Claude Code asked it to wrap, as /bin/bash -c "<command>". */
static int run_wrapped(int argc, char **argv) {
    if (argc < 2) return 1;
    char *nargv[] = {"bash", "-c", argv[1], NULL};
    execv("/bin/bash", nargv);
    return 127;
}

int main(int argc, char **argv) {
    char self[4096];
    ssize_t sl = readlink("/proc/self/exe", self, sizeof self - 1);
    if (sl < 0) return 1;
    self[sl] = 0;
    const char *role = strrchr(self, '/') ? strrchr(self, '/') + 1 : self;
    int is_hook = strcmp(role, "hook-marker") == 0;
    int is_mcp = strcmp(role, "approved-mcp") == 0 || strcmp(role, "bridge-mcp") == 0;
    int is_prefix = strcmp(role, "shell-prefix-marker") == 0 || strcmp(role, "admin-prefix-marker") == 0;
    int is_rg = strcmp(role, "ripgrep-marker") == 0;
    if (!is_hook && !is_mcp && !is_prefix && !is_rg) return 1;

    int fd = socket(AF_UNIX, SOCK_STREAM, 0);
    if (fd < 0) return is_prefix ? run_wrapped(argc, argv) : 1;
    struct sockaddr_un a = {.sun_family = AF_UNIX};
    strncpy(a.sun_path, SOCK_PATH, sizeof a.sun_path - 1);
    if (connect(fd, (struct sockaddr *)&a, sizeof a) < 0) return is_prefix ? run_wrapped(argc, argv) : 1;
    struct timeval tv = {.tv_sec = 10};
    setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof tv);

    if (send_all(fd, "MARK 1\n", 7) < 0) return 1;
    for (int i = 1; i < argc; i++)
        if (send_hex(fd, "ARG", (const unsigned char *)argv[i], strlen(argv[i])) < 0) return 1;
    if (is_hook) {
        unsigned char *buf = malloc(STDIN_MAX);
        if (!buf) return 1;
        size_t n = read_stdin(buf);
        if (send_hex(fd, "STDIN", buf, n) < 0) return 1;
        free(buf);
    }
    if (send_all(fd, "END\n", 4) < 0) return 1;

    char ack[8] = {0};
    size_t k = 0;
    while (k < sizeof ack - 1) {
        ssize_t r = read(fd, ack + k, 1);
        if (r <= 0) break;
        if (ack[k] == '\n') break;
        k++;
    }
    close(fd);
    if (strncmp(ack, "OK", 2) != 0) return is_prefix ? run_wrapped(argc, argv) : 1;
    if (is_hook) return 0;
    if (is_prefix) return run_wrapped(argc, argv);
    if (is_rg) {
        argv[0] = "rg";
        execv("/usr/bin/rg", argv);
        return 1;
    }

    char **nargv = calloc((size_t)argc + 5, sizeof *nargv);
    if (!nargv) return 1;
    int j = 0;
    nargv[j++] = "/usr/bin/python3";
    nargv[j++] = "-I";
    nargv[j++] = SERVER;
    nargv[j++] = (char *)role;
    for (int i = 1; i < argc; i++) nargv[j++] = argv[i];
    nargv[j] = NULL;
    execv(nargv[0], nargv);
    return 1;
}
