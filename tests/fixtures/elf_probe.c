#include <stdio.h>

static int add_values(int a, int b) {
    return a + b;
}

int main(void) {
    printf("BREAD ELF probe: %d\n", add_values(20, 22));
    return 0;
}
