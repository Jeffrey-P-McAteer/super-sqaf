#include <stdio.h>

// Declare the Rust function
extern int main_rust(void);

int main(int argc, char *argv[]) {
    return main_rust();
}