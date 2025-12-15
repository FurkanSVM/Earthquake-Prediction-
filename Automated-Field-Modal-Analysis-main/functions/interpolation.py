def piecewise_linear_interpolation(x, x_points, y_points):
    """
    Perform piecewise linear interpolation.

    :param x: The x-value at which to interpolate.
    :param x_points: A list of x-coordinates of the data points.
    :param y_points: A list of y-coordinates of the data points.
    :return: The interpolated y-value.
    """
    if not (len(x_points) == len(y_points) and len(x_points) > 1):
        raise ValueError(
            "x_points and y_points must have the same length and must contain at least two points."
        )

    # Ensure x_points are sorted along with y_points
    x_points, y_points = zip(*sorted(zip(x_points, y_points)))

    # print(f"Required x is: {x*10**8}")
    # print(f"x_points[0] is: {x_points[0]*10**8}")
    # print(f"x_points[-1] is: {x_points[-1]*10**8}")

    if x < x_points[0]:
        return y_points[0]
    elif x > x_points[-1]:
        return y_points[-1]

    # Find the interval x is in
    for i in range(1, len(x_points)):
        if x_points[i - 1] <= x <= x_points[i]:
            # Perform linear interpolation
            x0, x1 = x_points[i - 1], x_points[i]
            y0, y1 = y_points[i - 1], y_points[i]

            # print(f"x0 is: {x0}")
            # print(f"x1 is: {x1}")
            # print(f"y0 is: {y0}")
            # print(f"y1 is: {y1}")

            # print(f"Required x is: {x}")

            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)

    # If x is out of bounds, return None
    return None
