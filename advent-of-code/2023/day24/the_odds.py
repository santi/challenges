from typing import Optional


def get_intersection(
    hail1: tuple[float, float, float, float],
    hail2: tuple[float, float, float, float],
    bounding_box_x1: float,
    bounding_box_x2: float,
    bounding_box_y1: float,
    bounding_box_y2: float,
) -> Optional[tuple[float, float]]:
    x1, y1, vx1, vy1 = hail1
    x2, y2, vx2, vy2 = hail2
    if vx1 == vx2:
        return None
    t = (x2 - x1) / (vx1 - vx2)
    if t < 0:
        return None
    y = y1 + t * vy1
    if y < bounding_box_y1 or y > bounding_box_y2:
        return None
    x = x1 + t * vx1
    if x < bounding_box_x1 or x > bounding_box_x2:
        return None
    return x, y


def get_hails(lines) -> list[tuple[float, float, float, float]]:
    hails: list[tuple[float, float, float, float]] = []
    for line in lines:
        positions, speeds = line.strip().split("@")
        x, y, z = map(float, positions.split(","))
        vx, vy, vz = map(float, speeds.split(","))
        hails.append((x, y, vx, vy))
    return hails


LOWER_BOUND = 7  # 200_000_000_000_000
UPPER_BOUND = 27  # 400_000_000_000_000


def main():
    with open("day24/test.txt") as f:
        lines = f.readlines()
    hails = get_hails(lines)
    for hail in hails:
        print(hail)
    print()
    num_intersections: int = 0
    for i, hail1 in enumerate(hails):
        for hail2 in hails[i + 1 :]:
            intersection = get_intersection(
                hail1, hail2, LOWER_BOUND, UPPER_BOUND, LOWER_BOUND, UPPER_BOUND
            )
            if intersection:
                if (
                    LOWER_BOUND <= intersection[0] <= UPPER_BOUND
                    and LOWER_BOUND <= intersection[1] <= UPPER_BOUND
                ):
                    print(hail1, hail2, intersection, "is a valid intersection")
                    num_intersections += 1
    print(num_intersections)


if __name__ == "__main__":
    main()
