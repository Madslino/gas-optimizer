import matplotlib.pyplot as plt
import math

def to_list(x, T):
    if not isinstance(x, list):
        return [x] * T
    return x

def w_adjust(i_max_t, u_max_t, p_t):
    highest_p = max(p_t)
    return highest_p * max(max(i_max_t), max(u_max_t))

def w(t, dq, r, T, p_t, i_max_t, u_max_t):
    return w_adjust(i_max_t, u_max_t, p_t) + (math.exp(-r * (t/T)) * dq * p_t[t-1])

def gen_adj(q_0, q_min_t, q_max_t, u_max_t, i_max_t, T):
    adj = {}
    low_t, high_t = q_0, q_0
    q_min_t, q_max_t = to_list(q_min_t, T), to_list(q_max_t, T)
    u_max_t, i_max_t = to_list(u_max_t, T), to_list(i_max_t, T)

    for t in range(T):
        next_low = max(q_min_t[t], low_t - u_max_t[t])
        next_high = min(q_max_t[t], high_t + i_max_t[t])
        for q in range(low_t, high_t + 1):
            q_low = max(next_low, q - u_max_t[t])
            q_high = min(next_high, q + i_max_t[t])
            adj[(t, q)] = [(t + 1, q_adj) for q_adj in range(q_low, q_high + 1)]
        low_t, high_t = next_low, next_high

    dead = []
    for v in list(adj):
        if adj[v] == []: 
            del adj[v]
            dead.append(v)
    for v in adj:
        adj[v] = [w for w in adj[v] if w not in dead]

    for q in range(low_t, high_t + 1):
        adj[(T, q)] = []

    return adj

def dijkstra(graph, source, T, u_max_t, i_max_t, p_t, r):
    u_max_t, i_max_t = to_list(u_max_t, T), to_list(i_max_t, T)

    dist, prev, unvisited = {}, {}, []
    for vertex in graph:
        dist[vertex] = math.inf
        prev[vertex] = None
        unvisited.append(vertex)
    dist[source] = 0

    while unvisited: # not empty
        vertex = min(unvisited, key=dist.get)
        unvisited.remove(vertex)
        for adjecent in graph[vertex]:
            if adjecent in unvisited:
                t_a, q_a = adjecent #(t,q)
                t_v, q_v = vertex
                acc_weight = dist[vertex] + w(t_a, (q_a - q_v), r, T, p_t, i_max_t, u_max_t)
                if acc_weight < dist[adjecent]:
                    dist[adjecent] = acc_weight
                    prev[adjecent] = vertex
    return dist, prev

def fine(alpha, q, q_goal):
    if alpha is None or q_goal is None or q == q_goal:
        return 1
    return 1 - alpha

def total_return(dist, T, r, p_t, q_min_t, q_max_t, i_max_t, u_max_t, alpha=None, q_goal=None):
    q_min_t, q_max_t = to_list(q_min_t, T), to_list(q_max_t, T)
    u_max_t, i_max_t = to_list(u_max_t, T), to_list(i_max_t, T)
    valuation = {}
    for q in range(q_min_t[T-1], q_max_t[T-1] + 1):
        if (T, q) not in dist or dist[(T, q)] == math.inf:
            continue
        profit = T * w_adjust(i_max_t, u_max_t, p_t) - dist[(T, q)]
        remaining_value = math.exp(-r) * q * p_t[-1]
        valuation[(T, q)] = profit + remaining_value * fine(alpha, q, q_goal)
    return valuation

def path_finder(prev, valuation):
    best_q = max(valuation, key=valuation.get)
    path = [best_q]
    while prev[path[-1]] is not None:
        path.append(prev[path[-1]])
    path.reverse()
    return path

def graph_plot(graph, path):
    fig, ax = plt.subplots(figsize=(10, 6))
    for vertex in graph:
        t, q = vertex
        for adjacent in graph[vertex]:
            t_a, q_a = adjacent
            ax.plot([t, t_a], [q, q_a], color="lightgrey", linewidth=0.5)
        ax.plot(t, q, "o", color="grey", markersize=4)
    ax.plot([t for t, q in path], [q for t, q in path], "o-", color="dodgerblue", linewidth=2.5)
    ax.set_xlabel("Time period (t)")
    ax.set_ylabel("Gas quantity (ε × MWh)")
    ax.set_title('Optimal Gas Storage Path')
    plt.savefig("plot.pdf", format="pdf")  
    plt.show()

T = 12
q_0 = 5
q_min = 0
q_max = 10
u_max = 4
i_max = 4
p_t = [20, 22, 25, 18, 15, 15, 20, 19, 21, 12, 22, 25]
r = 0.04
q_goal = 5
alpha = 0.7
q_min_t = [0, 0, 0, 4, 4, 6, 6, 4, 4, 0, 0, 0]
q_max_t = [10, 10, 10, 10, 8, 8, 8, 8, 10, 10, 10, 10]
u_max_t = [4, 4, 2, 2, 1, 1, 1, 1, 2, 2, 4, 4]
i_max_t = [4, 4, 2, 2, 1, 1, 1, 1, 2, 2, 4, 4]

if __name__ == '__main__':
    graph = gen_adj(q_0, q_min_t, q_max_t, u_max_t, i_max_t, T)
    dist, prev = dijkstra(graph, (0, q_0), T, u_max_t, i_max_t, p_t, r)
    val = total_return(dist, T, r, p_t, q_min_t, q_max_t, i_max_t, u_max_t, alpha, q_goal)
    path = path_finder(prev, val)
    graph_plot(graph, path)