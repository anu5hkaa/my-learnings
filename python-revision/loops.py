#for loop
def count_vowels(alpha):
    count=0
    for i in alpha:
        if i in "aAEIOUeiou":
            count +=1
    return count
print(count_vowels("Machine Learning"))
#while loop
#steps to reduce a number to zero
def steps_to_zero(n):
    steps=0
    while n>0:
        if n%2==0:
            n=n//2
        else:
            n=n-1
        steps +=1
    return steps
print(steps_to_zero(14))
#range
def sum_of_evens(limit):
    total=0
    for n in range(2,limit+1,2):

        total+=n
    return total
print(sum_of_evens(10))
#table

for i in range(1, 6):                   # 1, 2, 3, 4, 5
    print(f"7 x {i} = {7 * i}")
 #prime (break,continnue)
def describe_prime(n):
    for d in range (2,n):
        if n%d ==0:
            print(n,"is not prime ,divisible by",d)
            break
    else:
        print(n,"is prime")
describe_prime(21)
#sq root as divisor
def is_prime(n):
    if n< 2:
        return False
    for d in range (2,int(n ** 0.5) +1):
        if n%d==0:
            return False
    return True
for n in range(1,20):
    if is_prime(n):
        print(n,end=" ")

#sum only valid score

def sum_valid(n):
    total=0
    for s in n:
        if s is None or s<0:
            continue
        total+=s
    return total
print(sum_valid([10,None,-6,9,9,45]))
#enumerate
def all_positions(items):
    positions = {}                        # word -> list of indexes
    for i, item in enumerate(items):
        if item not in positions:        
            positions[item] = []          
        positions[item].append(i)         
    return positions

result = all_positions(['cat', 'dog', 'cat', 'dog', 'meow'])
print(result)            
print(result['cat'])    
print(result['dog'])    
#nested loops
def triangle(rows):
    for r in range(1,rows+1):
        line=''
        for _ in range(r):
            line+= "*"
        print(line)
triangle(6)
