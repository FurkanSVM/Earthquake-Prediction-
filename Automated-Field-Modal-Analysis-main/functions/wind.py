def calculateWindSpeed(winddata, fs):
    # Calculate max and avarage wind speeds for 1,2,3,5,10,60,600 second intervals
    import pandas as pd
    from numpy import max, mean

    durations = [1, 2, 3, 5, 10, 60, 600]  # Durations in seconds

    results = {}

    for duration in durations:
        segment_length = fs * duration
        num_segments = len(winddata) // segment_length
        max_vals = []
        avg_vals = []

        for i in range(num_segments):
            segment = winddata[i * segment_length : (i + 1) * segment_length]
            max_vals.append(round(max(segment), 3))
            avg_vals.append(round(mean(segment), 3))

        results[f"{duration}s-Max"] = max_vals
        results[f"{duration}s-Avg"] = avg_vals

    # Convert the results to lists to ensure they are not generators
    for key in results:
        results[key] = list(results[key])

    # Find the maximum length of lists
    max_length = max(len(v) for v in results.values())

    # Convert the results dictionary to a DataFrame
    df = pd.DataFrame(dict([(k, pd.Series(v)) for k, v in results.items()]))

    return df
