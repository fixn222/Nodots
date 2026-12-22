/* Makes Sway's CPU renderer (wlroots 0.18, pixman) draw in normal memory.
 *
 * wlroots draws straight into screen memory ("dumb buffers"). The CPU can write that quickly but reads it
 * about 200 times slower than RAM, and see-through windows need reads: 180 ms for one 1920x1080 frame here.
 * This gives each such buffer a copy in RAM to draw in, and copies the finished frame to the screen (0.8 ms).
 *
 * Loaded into Sway with LD_PRELOAD by "nodots --cpu". Build: see build.sh next to this file. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
#include <string.h>
#include <wlr/interfaces/wlr_buffer.h>

struct shadow {
	struct wlr_buffer *buffer;
	void *screen, *ram;
	size_t size;
	bool writing;
	struct wl_listener destroy;
	struct shadow *next;
};
static struct shadow *shadows;

static bool (*real_begin)(struct wlr_buffer *, uint32_t, void **, uint32_t *, size_t *);
static void (*real_end)(struct wlr_buffer *);

__attribute__((constructor)) static void init(void) {
	real_begin = dlsym(RTLD_NEXT, "wlr_buffer_begin_data_ptr_access");
	real_end = dlsym(RTLD_NEXT, "wlr_buffer_end_data_ptr_access");
	unsetenv("LD_PRELOAD"); /* only Sway needs this, not the programs it starts */
}

static struct shadow *find(struct wlr_buffer *buffer) {
	struct shadow *s = shadows;
	while (s && s->buffer != buffer) s = s->next;
	return s;
}

static void handle_destroy(struct wl_listener *listener, void *data) {
	struct shadow *s = wl_container_of(listener, s, destroy), **p = &shadows;
	while (*p != s) p = &(*p)->next;
	*p = s->next;
	wl_list_remove(&s->destroy.link);
	free(s->ram);
	free(s);
}

bool wlr_buffer_begin_data_ptr_access(struct wlr_buffer *buffer, uint32_t flags,
		void **data, uint32_t *format, size_t *stride) {
	if (!real_begin(buffer, flags, data, format, stride)) return false;
	struct shadow *s = find(buffer);
	if (!s) {
		/* Only screen buffers offer both a pointer and a dmabuf; windows' buffers offer one of them. */
		struct wlr_dmabuf_attributes dmabuf;
		if (!wlr_buffer_get_dmabuf(buffer, &dmabuf)) return true;
		size_t size = *stride * buffer->height;
		if (!(s = calloc(1, sizeof(*s)))) return true;
		if (posix_memalign(&s->ram, 4096, size)) { free(s); return true; }
		memcpy(s->ram, *data, size);
		s->buffer = buffer;
		s->screen = *data;
		s->size = size;
		s->destroy.notify = handle_destroy;
		wl_signal_add(&buffer->events.destroy, &s->destroy);
		s->next = shadows;
		shadows = s;
	}
	s->writing = flags & WLR_BUFFER_DATA_PTR_ACCESS_WRITE;
	*data = s->ram;
	return true;
}

void wlr_buffer_end_data_ptr_access(struct wlr_buffer *buffer) {
	struct shadow *s = find(buffer);
	if (s && s->writing) {
		memcpy(s->screen, s->ram, s->size);
		s->writing = false;
	}
	real_end(buffer);
}
