#include <stdio.h>
#include <stdlib.h>

// Declare the Rust function that takes argc and argv
extern int main_rust(int argc, char **argv);

int main(int argc, char *argv[]) {
    return main_rust(argc, argv);
}