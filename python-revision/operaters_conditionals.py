#sum of digits
def digit_sum(n):
    n=abs(n)
    total =0
    while n >0 :
        total = total + n % 10
        n= n//10
        return total
print(digit_sum(1234), digit_sum(-905), digit_sum(0)) 
#reverse an integer
#how many batchs?
def batches(num_samples,batch_size):
    return (num_samples+batch_size -1)//batch_size

print(batches(1050, 32), batches(64, 32), batches(1, 32)) 
# triangle
def triangle_type(a,b,c):
    if a<=0 or b<=0 or c<0:
        return "invalid"
    if not(a+b>c and a+c >b and b+c >a):
        return "invalid"
    elif a==b or b==c or c==a:
        return "isosceles"
    elif a==b==c:
        return "equilateral"
    else:
        return "scalene"

print(triangle_type(3, 3, 3), triangle_type(3, 3, 5), triangle_type(3, 4, 5), triangle_type(1, 2, 3))
#leap year
def is_leap_year(year):
    return(year % 4==0 and year %100 !=0) or year % 400==0
print(is_leap_year(2024), is_leap_year(2028),is_leap_year(1900),is_leap_year(2000))
#password validator
def is_strong(password):
    if len(password) < 8:
        return False
    has_digit = False
    has_upper = False
    for ch in password:            # look at each character
        if ch == " ":
            return False           # no spaces allowed
        if ch.isdigit():
            has_digit = True
        if ch.isupper():
            has_upper = True
    return has_digit and has_upper

print(is_strong("Hello123"), is_strong("hello123"), is_strong("Hello 123"), is_strong("Hi1"))
#match case
def calculate(a,op,b):
    match op:
        case "+":
            return a+b
        case "-":
            return a-b
        case "*":
            return a*b
        case "/" if b==0:
            return "error: division by zero"
        case "/":
            return a/b
        case _:
            return f"error:unknown operator{op!r}"
print(calculate(6, "+", 2), calculate(6, "/", 0), calculate(6, "/", 4), calculate(6, "^", 2))       
#handle api status code
def handle_status(code):
    match code:
        case 200 | 201:
            return "success"
        case 401 | 403:
            return "auth error: check API key"
        case 429:
            return "rate limited: retry later"
        case c if 500 <= c < 600:
            return "server error: retry with backoff"
        case _:
            return "unexpected: log and alert"

for code in (200, 403, 429, 502, 302):
    print(code, "->", handle_status(code))
