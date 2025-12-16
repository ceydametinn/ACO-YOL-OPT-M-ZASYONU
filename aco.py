import math
import random
from typing import List, Optional, Tuple

Number = float


def tour_length(order: List[int], dist: List[List[Number]]) -> Number:
    total = 0.0
    for i in range(len(order) - 1):
        total += dist[order[i]][order[i + 1]]
    total += dist[order[-1]][order[0]]
    return total


def run_aco(
    dist: List[List[Number]],
    alpha: float = 1.0,
    beta: float = 5.0,
    rho: float = 0.5,
    num_ants: int = 20,
    iterations: int = 100,
    q: float = 1.0,
    seed: Optional[int] = None,
) -> Tuple[List[int], Number, List[Number]]:
    """
    Basit ACO (Ant System) uygulaması.
    dist: simetrik mesafe matrisi (i->j km).
    alpha: feromon etkisi.
    beta: sezgisel (1/d) etkisi.
    rho: buharlaşma oranı.
    num_ants: iterasyon başına karınca sayısı.
    iterations: toplam iterasyon.
    q: feromon güncelleme katsayısı (q/mesafe).
    seed: tekrarlanabilirlik için isteğe bağlı tohum.
    """
    if seed is not None:
        random.seed(seed)

    n = len(dist)
    pheromone = [[1.0 for _ in range(n)] for _ in range(n)]
    best_route: List[int] | None = None
    best_distance = math.inf
    best_history: List[Number] = []

    def select_next(current: int, unvisited: List[int]) -> int:
        weights = []
        for j in unvisited:
            tau = pheromone[current][j] ** alpha
            # küçük d için büyük ağırlık; d=0 olursa küçük epsilon ile koru
            eta = (1.0 / max(dist[current][j], 1e-9)) ** beta
            weights.append(tau * eta)
        total = sum(weights)
        if total <= 0:
            return random.choice(unvisited)
        r = random.random() * total
        cumulative = 0.0
        for idx, w in enumerate(weights):
            cumulative += w
            if r <= cumulative:
                return unvisited[idx]
        return unvisited[-1]

    for _ in range(iterations):
        routes: List[List[int]] = []
        lengths: List[Number] = []

        for _ in range(num_ants):
            start = random.randrange(n)
            route = [start]
            unvisited = [i for i in range(n) if i != start]
            while unvisited:
                current = route[-1]
                nxt = select_next(current, unvisited)
                route.append(nxt)
                unvisited.remove(nxt)
            routes.append(route)
            lengths.append(tour_length(route, dist))

        # En iyi güncelle
        for route, length in zip(routes, lengths):
            if length < best_distance:
                best_distance = length
                best_route = route[:]

        # Feromon buharlaşma
        for i in range(n):
            for j in range(n):
                pheromone[i][j] *= (1.0 - rho)
                if pheromone[i][j] < 1e-12:
                    pheromone[i][j] = 1e-12

        # Feromon ekleme
        for route, length in zip(routes, lengths):
            deposit = q / max(length, 1e-9)
            for i in range(len(route) - 1):
                a, b = route[i], route[i + 1]
                pheromone[a][b] += deposit
                pheromone[b][a] += deposit
            # başlangıca dönüş
            a, b = route[-1], route[0]
            pheromone[a][b] += deposit
            pheromone[b][a] += deposit

        best_history.append(best_distance)

    assert best_route is not None
    return best_route, best_distance, best_history


