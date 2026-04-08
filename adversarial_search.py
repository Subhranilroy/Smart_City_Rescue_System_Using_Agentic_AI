import random

def adversarial_choice(hospitals):

    safe = []

    for h in hospitals:

        # simulate 30% chance of blocked route
        blocked = random.random() < 0.3

        if not blocked:
            safe.append(h)

    # if all blocked, return original list
    return safe if safe else hospitals