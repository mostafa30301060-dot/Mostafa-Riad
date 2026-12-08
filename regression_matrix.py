import numpy as np


def read_integer(prompt: str, minimum: int = 1) -> int:
    """Read an integer at least minimum, retrying invalid entries."""
    while True:
        try:
            value = int(input(prompt))
            if value < minimum:
                print(f"Please enter an integer greater than or equal to {minimum}.")
                continue
            return value
        except ValueError:
            print("Invalid input. Please enter a whole number.")


def read_float(prompt: str) -> float:
    """Read a finite numeric value, retrying invalid entries."""
    while True:
        try:
            value = float(input(prompt))
            if not np.isfinite(value):
                raise ValueError
            return value
        except ValueError:
            print("Invalid input. Please enter a finite number.")


def get_input() -> tuple[np.ndarray, np.ndarray]:
    """Read the observations, predictors, and responses from the terminal."""
    n = read_integer("Number of observations (n): ")
    k = read_integer("Number of predictor variables (k): ")
    if n < k + 1:
        raise ValueError(
            f"At least k + 1 = {k + 1} observations are required for {k} predictors and an intercept."
        )

    predictors = np.empty((n, k), dtype=float)
    response = np.empty((n, 1), dtype=float)
    for i in range(n):
        print(f"\nObservation {i + 1}:")
        for j in range(k):
            predictors[i, j] = read_float(f"  X{j + 1}: ")
        response[i, 0] = read_float("  Y: ")
    return predictors, response


def construct_matrices(predictors: np.ndarray, response: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Add the intercept column and return the design matrix and response vector."""
    design = np.column_stack((np.ones(predictors.shape[0]), predictors))
    return design, response.reshape(-1, 1)


def calculate_matrix_operations(design: np.ndarray, response: np.ndarray):
    """Compute and display normal-equation matrices in the requested order."""
    transpose = design.T
    xtx = transpose @ design
    xty = transpose @ response
    print("\n1. Transpose of the design matrix (X^T):")
    print(np.array2string(transpose, precision=6, suppress_small=True))
    print("\n2. Product X^T X:")
    print(np.array2string(xtx, precision=6, suppress_small=True))
    print("\n3. Product X^T Y:")
    print(np.array2string(xty, precision=6, suppress_small=True))
    try:
        inverse = np.linalg.inv(xtx)
    except np.linalg.LinAlgError as exc:
        raise ValueError(
            "X^T X is singular. The inverse matrix method cannot produce a unique solution for this data. "
            "Check for linearly dependent predictors or insufficient independent observations."
        ) from exc
    print("\n4. Inverse (X^T X)^-1:")
    print(np.array2string(inverse, precision=6, suppress_small=True))
    return transpose, xtx, xty, inverse


def calculate_regression_coefficients(inverse: np.ndarray, xty: np.ndarray) -> np.ndarray:
    """Calculate coefficients by the requested inverse normal-equation method."""
    coefficients = inverse @ xty
    print("\nRegression coefficients:")
    for i, value in enumerate(coefficients[:, 0]):
        name = "b0 (intercept)" if i == 0 else f"b{i} (X{i})"
        print(f"  {name} = {value:.10g}")
    return coefficients


def display_regression_equation(coefficients: np.ndarray) -> None:
    """Print the fitted equation with explicit signs for non-intercept terms."""
    values = coefficients[:, 0]
    equation = f"Ŷ = {values[0]:.10g}"
    for i, value in enumerate(values[1:], start=1):
        equation += f" {'+' if value >= 0 else '-'} {abs(value):.10g}X{i}"
    print("\nEstimated regression equation:")
    print(equation)


def calculate_sums_of_squares(response: np.ndarray, fitted: np.ndarray) -> None:
    """Calculate SST, SSR, SSE and verify their decomposition numerically."""
    observed = response[:, 0]
    predicted = fitted[:, 0]
    mean = float(np.mean(observed))
    sst = float(np.sum((observed - mean) ** 2))
    ssr = float(np.sum((predicted - mean) ** 2))
    sse = float(np.sum((observed - predicted) ** 2))
    print("\nSums of squares:")
    print(f"  SST = {sst:.10g}")
    print(f"  SSR = {ssr:.10g}")
    print(f"  SSE = {sse:.10g}")
    print(f"  SSR + SSE = {ssr + sse:.10g}")
    print(f"  SST = SSR + SSE: {np.isclose(sst, ssr + sse, rtol=1e-8, atol=1e-10)}")


def predict_new_value(coefficients: np.ndarray) -> None:
    """Read a new predictor row and print its estimated response."""
    print("\nEnter predictor values for a new observation:")
    values = [read_float(f"  X{i}: ") for i in range(1, coefficients.shape[0])]
    row = np.array([1.0, *values])
    prediction = float(row @ coefficients[:, 0])
    print(f"\nPredicted response (Y_predicted) = {prediction:.10g}")


def main() -> None:
    """Run the interactive ordinary least squares matrix-method program."""
    try:
        predictors, response = get_input()
        design, response = construct_matrices(predictors, response)
        print("\nDesign Matrix (X), including intercept:")
        print(f"Shape: {design.shape[0]} x {design.shape[1]}")
        print(np.array2string(design, precision=6, suppress_small=True))
        print("\nResponse Vector (Y):")
        print(f"Shape: {response.shape[0]} x {response.shape[1]}")
        print(np.array2string(response, precision=6, suppress_small=True))

        # Guard against rank deficiency before relying on numerical inversion.
        if np.linalg.matrix_rank(design) < design.shape[1]:
            raise ValueError(
                "The design matrix does not have full column rank, so X^T X is singular. "
                "The inverse matrix method cannot produce a unique solution for this data."
            )
        _, _, xty, inverse = calculate_matrix_operations(design, response)
        coefficients = calculate_regression_coefficients(inverse, xty)
        display_regression_equation(coefficients)
        calculate_sums_of_squares(response, design @ coefficients)
        predict_new_value(coefficients)
    except (ValueError, np.linalg.LinAlgError) as exc:
        print(f"\nError: {exc}")


if __name__ == "__main__":
    main()
