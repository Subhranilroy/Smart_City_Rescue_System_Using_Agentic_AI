def csp_filter(hospitals):

    valid = []

    for h in hospitals:
        name = h[1]
        lat = h[2]
        lng = h[3]

        # Constraint 1: valid coordinates
        if lat is None or lng is None:
            continue

        # Constraint 2: within city boundary
        if not (20.0 < lat < 21.0 and 85.0 < lng < 86.0):
            continue

        # Constraint 3: hospital name exists
        if name.strip() == "":
            continue

        valid.append(h)

    return valid