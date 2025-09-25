.data
	v: .long 10, 5, 3, 15, 6, 10, 15
	n: .long 7
	x: .space 4
	mx:.long 0
	ct:.long 0

	sf:asciz "%ld"
	pf:asciz "Maximul este %ld si apare de %ld ori"
.text
.global main
main:

	# -----------------------------------------------------------------------------CITIRE
	#scanf("%ld", n)
	pushl $n
	pushl $fs
	call scanf
	add $8 %esp

	mov n, %ecx
	inc %ecx
for:
	#scanf("%ld", x)
	pushl $x
	puhsl $fs
	call scanf
	add $8 %esp

	dec %ecx
	mov x, %eax
	mov %eax, v(,%ecx,4)
	inc %ecx
loop for

	# -----------------------------------------------------------------------------REZOLVARE
	mov n, %ecx
	inc %ecx
for:
	dec %ecx
	mov v(,%ecx,4), %eax
	inc %ecx

	cmp mx, %eax
	je equal
	jg greater
	jmp end

equal:
	inc ct
	jmp end
greater:
	mov %eax, mx
	mov $1, %ebx
	mov %ebx, ct
end:
loop for

	# -----------------------------------------------------------------------------AFISARE
	#printf("Maximul este %ld si apare de %ld ori", mx, ct)
	pushl $ct
	pushl $mx
	pushl $pf
	call printf
	add $12, %esp

	mov $1, %eax
	mov $0, %ebx
	int $0x80
