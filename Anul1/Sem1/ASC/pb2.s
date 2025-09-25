.data
	v: .long 10, 5, 3, 15, 6, 10, 15
	n: .long 7

	fs:asciz "%ld"
.text

proc:
	pushl %ebp
	mov %esp, %ebp
	# ------------

	mov 12(%ebp), %eax
	muv $-2, %ebx
	imul %ebx
	sub %eax, %esp             # esp = esp -2n
	mov %esp, %esi

	mov $0, %edx
	mov 12(%ebp), %eax
	muv $2, %ebx
	div %ebx
	mov %eax, %ecx
	inc %ecx
for2:
	dec %ecx
	#esi[i] = v[2i] + v[2i + 1]
	#(%esi, %ecx, 4) = (8(%ebp), 2*%ecx, 4) + (8(%ebp), 2*%ecx + 1, 4)
	mov %ecx, %eax                     # eax = ecx = i
	mov $2, %ebx                       # ebx = 2
	mul %ebx                           # eax = 2eax = 2i
	mov (8(%ebp), %eax, 4), %ebx       # ebx = (8(%ebp), %eax, 4) = (8(%ebp), 2i, 4) = v[2i]
	inc %eax                           # eax = eax + 1 = 2i + 1
	add(8(%ebp), %eax, 4), %ebx        # ebx = ebx + (8(%ebp), %eax, 4) = v[2i] + (8(%ebp), 2i + 1, 4) = v[2i] + v[2i + 1]
	mov %ebx, (%esi, %ecx, 4)          # esi[ecx] = ebx => esi[i] = v[2i] + v[2i + 1]
	inc %ecx
loop for2

	mov $0, %edx
	mov 12(%ebp), %eax
	mov $2, %ebx
	div %ebx
	mov %eax, %ecx
	inc %ecx
for3:
	dec %ecx
	#print("%ld", esi[i])
	pushl (%esi, %ecx, 4)
	pushl fs
	call printf
	add $8, %esp
	inc %ecx
loop for3

	# ------------
	pop %ebp
	ret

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
for1:
	#scanf("%ld", x)
	pushl $x
	puhsl $fs
	call scanf
	add $8 %esp

	dec %ecx
	mov x, %eax
	mov %eax, v(,%ecx,4)
	inc %ecx
loop for1

	pushl n
	pushl $v
	call proc
	add $8, %esp

	mov $1, %eax
	mov $0, %ebx
	int $0x80
