.data
    x: .long 5

.text
.global main
main:

return:
    mov $1, %eax
    mov $0, %ebx
    int $0x80