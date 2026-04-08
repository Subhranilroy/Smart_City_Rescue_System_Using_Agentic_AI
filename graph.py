import matplotlib.pyplot as plt

def show_graph():

    algorithms = ["RL", "CSP", "Adversarial"]

    efficiency = [85, 70, 80]
    speed = [75, 90, 78]

    x = range(len(algorithms))

    plt.figure()

    plt.bar(x, efficiency)
    plt.xticks(x, algorithms)
    plt.title("Efficiency Comparison of AI Algorithms")
    plt.ylabel("Efficiency Score")

    plt.show()