import random

# create random list
rand_list = [random.randint(1, 20) for _ in range(10)]
print("Random numbers: ", rand_list)

# filter numbers below 10 using list comprehension
list_comprehension_below_10 = [num for num in rand_list if num < 10]
print("Numbers below 10 (using list comprehension): ", list_comprehension_below_10)

# filter numbers below 10 using filter
list_comprehension_below_10_with_filter = list(filter(lambda x: x < 10, rand_list))
print("Numbers below 10 (using filter): ", list_comprehension_below_10_with_filter)
