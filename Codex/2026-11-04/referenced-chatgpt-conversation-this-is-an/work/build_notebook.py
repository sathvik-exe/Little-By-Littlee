import json
from pathlib import Path

cells = []
def md(s):
    cells.append({"cell_type":"markdown","metadata":{},"source":s.splitlines(True)})
def code(s):
    cells.append({"cell_type":"code","execution_count":None,"metadata":{},"outputs":[],"source":s.splitlines(True)})

md("""# Dimensionality Reduction: PCA, LDA, and t-SNE

**Goal.** Learn why and how we reduce the number of features, then practice PCA with scikit-learn and NumPy. This notebook runs from top to bottom in Google Colab or a local Jupyter notebook.

We will use a small synthetic dataset for quick, intuitive plots and the built-in **Wine** dataset as a standard real-data option. The real dataset is loaded locally through scikit-learn; no download is needed.

## Learning outcomes
- Explain dimensionality reduction and the difference between feature selection and feature extraction.
- Standardize features and fit PCA; interpret explained variance and principal components.
- Reconstruct data approximately with `inverse_transform` and select a component count.
- Implement PCA from scratch with NumPy using covariance eigendecomposition.
- Recognize the roles and limitations of supervised LDA and visualization-focused t-SNE.
""")
md("""## 0. Setup

The libraries below are commonly preinstalled in Colab. If a local environment reports a missing package, install it in a separate terminal with `pip install numpy pandas matplotlib scikit-learn` and restart the kernel.""")
code("""import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.datasets import load_wine, make_classification
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.manifold import TSNE
from sklearn.pipeline import make_pipeline

SEED = 42
np.random.seed(SEED)
plt.style.use("seaborn-v0_8-whitegrid")
print("NumPy:", np.__version__)
""")
md("""## 1. What is dimensionality reduction?

A dataset with *p* measured features lives in a *p*-dimensional feature space. Dimensionality reduction maps it to fewer numbers while trying to preserve useful structure. It can make data easier to visualize, reduce redundancy/noise, and sometimes speed up later models.

- **Feature selection** keeps a subset of the original columns.
- **Feature extraction** creates new columns from combinations of the originals. PCA, LDA, and t-SNE are extraction methods.
- **PCA is unsupervised:** it looks only at feature values `X`, not labels `y`. It finds directions with high overall variance.
- **LDA is supervised:** it uses labels `y` to find directions that separate classes.
- **t-SNE is unsupervised and nonlinear:** it aims to preserve local neighborhoods, mostly for visualization. Its axes/distances between far-away groups are not generally interpretable, and it is not usually a preprocessing step for a predictive model.

Reducing dimensions can lose information. A low-dimensional plot is a view of data, not proof that clusters or class boundaries truly exist.""")
md("""## 2. Small synthetic dataset

Create three classes in five dimensions, with correlated and noisy features. We keep labels only so that we can color plots; PCA itself will not receive them.""")
code("""X_small, y_small = make_classification(
    n_samples=180, n_features=5, n_informative=3, n_redundant=1,
    n_repeated=0, n_classes=3, n_clusters_per_class=1,
    class_sep=1.5, random_state=SEED
)
feature_names_small = [f"feature_{i+1}" for i in range(X_small.shape[1])]
small_df = pd.DataFrame(X_small, columns=feature_names_small)
small_df["class"] = y_small
display(small_df.head())
print("Feature matrix shape:", X_small.shape, "(rows, columns)")
""")
md("""## 3. Standardize before PCA

PCA is affected by feature scales because variance is measured in squared units. If columns have very different units or ranges, standardize each feature using training data only:

`z = (x - mean) / standard deviation`

After standardization, each training feature has mean approximately 0 and standard deviation approximately 1. For a real prediction task, fit the scaler on the training split only (a pipeline helps prevent leakage).""")
code("""scaler_small = StandardScaler()
X_small_scaled = scaler_small.fit_transform(X_small)
print("Means after scaling (approx. 0):", np.round(X_small_scaled.mean(axis=0), 3))
print("Standard deviations (approx. 1):", np.round(X_small_scaled.std(axis=0), 3))
""")
md("""## 4. PCA with scikit-learn

`fit` learns the principal directions from the input. `transform` projects every row into those directions. Here we first retain all five components so we can inspect the full variance distribution. Labels are used only for plot colors.""")
code("""pca_all = PCA()  # by default, retain min(n_samples, n_features) components
X_small_all_pc = pca_all.fit_transform(X_small_scaled)

print("Transformed shape:", X_small_all_pc.shape)
print("Explained variance ratio:", np.round(pca_all.explained_variance_ratio_, 4))
print("Cumulative ratio:", np.round(np.cumsum(pca_all.explained_variance_ratio_), 4))
print("Components shape:", pca_all.components_.shape)
""")
md("""### Explained variance and components

- `explained_variance_ratio_[i]` is the fraction of total variance captured by principal component *i*.
- `components_[i]` contains the weights (loadings) defining component *i* as a linear combination of the standardized original features. Each row is a component; each column corresponds to an input feature.
- Components are ordered from highest to lowest variance and are orthogonal.

The sign of a component is arbitrary: multiplying all its loadings and scores by −1 describes the same axis. A large absolute loading means that feature contributes strongly to that component, but the sign depends on the chosen axis orientation.""")
code("""loadings = pd.DataFrame(
    pca_all.components_.T,
    index=feature_names_small,
    columns=[f"PC{i+1}" for i in range(pca_all.n_components_)]
)
display(loadings.round(3))
""")
md("""### Scree plot and cumulative explained variance""")
code("""ratios = pca_all.explained_variance_ratio_
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
axes[0].bar(np.arange(1, len(ratios)+1), ratios)
axes[0].set(title="Variance explained by each PC", xlabel="Principal component", ylabel="Explained variance ratio")
axes[1].plot(np.arange(1, len(ratios)+1), np.cumsum(ratios), marker="o")
axes[1].axhline(0.90, color="tomato", linestyle="--", label="90% reference")
axes[1].set(ylim=(0, 1.03), title="Cumulative explained variance", xlabel="Number of components", ylabel="Cumulative ratio")
axes[1].legend()
plt.tight_layout()
plt.show()
""")
md("""### Project to two dimensions

`n_components=2` asks PCA to keep the first two principal components. The scatter plot uses known class labels to color points after projection; PCA did not use those labels.""")
code("""pca_2 = PCA(n_components=2)
X_small_2d = pca_2.fit_transform(X_small_scaled)
print("Variance retained by 2 PCs:", round(pca_2.explained_variance_ratio_.sum(), 3))

plt.figure(figsize=(7, 5))
scatter = plt.scatter(X_small_2d[:, 0], X_small_2d[:, 1], c=y_small, cmap="viridis", alpha=0.8)
plt.xlabel("PC1")
plt.ylabel("PC2")
plt.title("Synthetic data projected onto first two PCs")
plt.legend(*scatter.legend_elements(), title="Class")
plt.show()
""")
md("""### Choosing `n_components`

There is no universal correct component count. Common practical choices are:
1. Keep enough PCs to reach a target cumulative variance (for example 90% or 95%).
2. Inspect a scree plot / elbow.
3. For a predictive task, tune the number of components using validation performance inside a pipeline. High explained variance alone does not guarantee good prediction.

The next cell finds the smallest count reaching 90%. You can also pass a float such as `PCA(n_components=0.90)` to ask scikit-learn to retain enough components for that variance level (with a solver that supports it).""")
code("""target_variance = 0.90
n_for_target = int(np.searchsorted(np.cumsum(pca_all.explained_variance_ratio_), target_variance) + 1)
print(f"Components needed for at least {target_variance:.0%} variance: {n_for_target}")

pca_90 = PCA(n_components=target_variance)
X_small_90 = pca_90.fit_transform(X_small_scaled)
print("PCA selected:", pca_90.n_components_, "components")
print("Achieved variance:", round(pca_90.explained_variance_ratio_.sum(), 4))
""")
md("""### `inverse_transform`: approximate reconstruction

Projecting into fewer dimensions discards information. `inverse_transform` maps the reduced coordinates back to the standardized feature space; it cannot recover discarded detail. We compare mean squared reconstruction error before and after reducing to two PCs.""")
code("""X_small_2d_reconstructed = pca_2.inverse_transform(X_small_2d)
reconstruction_mse = np.mean((X_small_scaled - X_small_2d_reconstructed) ** 2)
print("Mean squared reconstruction error with 2 PCs:", round(reconstruction_mse, 4))
print("Original standardized shape:", X_small_scaled.shape)
print("Reduced shape:", X_small_2d.shape)
""")
md("""## 5. PCA from scratch with NumPy

For centered data matrix `X` with *n* rows and *p* columns, the sample covariance matrix is `X.T @ X / (n - 1)`. Its eigenvectors are principal directions; eigenvalues give the variance along each direction. We sort eigenvalues from largest to smallest, keep the first `k` eigenvectors, and project.

We center but do not standardize inside this function: this makes the algorithm explicit. In practice, standardize first when feature scales differ. Eigenvectors may have signs opposite to scikit-learn's; scores remain equivalent up to those sign flips.""")
code("""def pca_numpy(X, n_components):
    """Basic PCA via covariance eigendecomposition; returns scores and fitted quantities."""
    X = np.asarray(X, dtype=float)
    if X.ndim != 2:
        raise ValueError("X must be a 2D array")
    if not 1 <= n_components <= min(X.shape):
        raise ValueError("n_components must be between 1 and min(n_samples, n_features)")

    mean = X.mean(axis=0)
    X_centered = X - mean
    covariance = X_centered.T @ X_centered / (X.shape[0] - 1)
    eigenvalues, eigenvectors = np.linalg.eigh(covariance)  # symmetric matrix
    order = np.argsort(eigenvalues)[::-1]
    eigenvalues = eigenvalues[order]
    eigenvectors = eigenvectors[:, order]
    components = eigenvectors[:, :n_components]  # columns are directions
    scores = X_centered @ components
    variance_ratio = eigenvalues / eigenvalues.sum()

    return {
        "scores": scores,
        "mean": mean,
        "components": components,
        "eigenvalues": eigenvalues,
        "variance_ratio": variance_ratio,
        "covariance": covariance,
    }

scratch = pca_numpy(X_small_scaled, n_components=2)
print("Covariance matrix shape:", scratch["covariance"].shape)
print("Components shape (features x k):", scratch["components"].shape)
print("Scores shape (samples x k):", scratch["scores"].shape)
print("Variance ratio:", np.round(scratch["variance_ratio"][:2], 4))
""")
md("""Compare the custom result to sklearn. The covariance approach is easy to learn, though SVD is often numerically preferable for very wide or poorly conditioned data.""")
code("""# Coordinates agree up to sign flips of individual principal axes.
print("Absolute correlations between corresponding PC scores:")
for j in range(2):
    corr = np.corrcoef(scratch["scores"][:, j], X_small_2d[:, j])[0, 1]
    print(f"PC{j+1}: {abs(corr):.6f}")

plt.figure(figsize=(7, 5))
plt.scatter(scratch["scores"][:, 0], scratch["scores"][:, 1], c=y_small, cmap="viridis", alpha=0.8)
plt.xlabel("Scratch PC1 score")
plt.ylabel("Scratch PC2 score")
plt.title("NumPy PCA projection (colored by label for display)")
plt.show()
""")
md("""### Optional NumPy PCA with SVD

SVD gives principal directions without explicitly forming the covariance matrix. For centered matrix `X = U S Vᵀ`, rows of `Vᵀ` are principal directions and `S²/(n−1)` are sample variances.""")
code("""def pca_numpy_svd(X, n_components):
    X = np.asarray(X, dtype=float)
    mean = X.mean(axis=0)
    X_centered = X - mean
    U, singular_values, Vt = np.linalg.svd(X_centered, full_matrices=False)
    components = Vt[:n_components].T
    scores = X_centered @ components
    eigenvalues = singular_values**2 / (X.shape[0] - 1)
    return scores, components, eigenvalues / eigenvalues.sum()

svd_scores, svd_components, svd_ratios = pca_numpy_svd(X_small_scaled, 2)
print("SVD PCA variance ratios:", np.round(svd_ratios, 4))
""")
md("""## 6. Standard real dataset option: Wine

The Wine dataset has 13 numeric chemical measurements and three cultivar classes. Set `USE_WINE_EXAMPLE = True` to use it for the next cells. It is included with scikit-learn, so it does not require internet access. This example also demonstrates a pipeline that keeps scaling and PCA together.""")
code("""USE_WINE_EXAMPLE = True
if USE_WINE_EXAMPLE:
    wine = load_wine(as_frame=True)
    X_real = wine.data
    y_real = wine.target.to_numpy()
    real_feature_names = list(X_real.columns)
    print("Dataset:", wine.DESCR.splitlines()[0])
    print("Rows, features:", X_real.shape)
    print("Classes:", dict(zip(*np.unique(y_real, return_counts=True))))
    display(X_real.head())
else:
    print("Wine example skipped. Set USE_WINE_EXAMPLE = True to run it.")
""")
code("""if USE_WINE_EXAMPLE:
    wine_pca = make_pipeline(StandardScaler(), PCA(n_components=2))
    X_real_2d = wine_pca.fit_transform(X_real)
    fitted_pca = wine_pca.named_steps["pca"]
    print("2-PC variance retained:", round(fitted_pca.explained_variance_ratio_.sum(), 3))

    plt.figure(figsize=(7, 5))
    scatter = plt.scatter(X_real_2d[:, 0], X_real_2d[:, 1], c=y_real, cmap="viridis", alpha=0.8)
    plt.xlabel("PC1")
    plt.ylabel("PC2")
    plt.title("Wine dataset: PCA projection")
    plt.legend(*scatter.legend_elements(), title="Cultivar")
    plt.show()
    display(pd.DataFrame(
        fitted_pca.components_.T,
        index=real_feature_names,
        columns=["PC1 loading", "PC2 loading"]
    ).sort_values("PC1 loading", key=np.abs, ascending=False).head(8).round(3))
""")
md("""## 7. LDA: supervised dimensionality reduction

Linear Discriminant Analysis uses labels. It seeks directions with high between-class separation relative to within-class spread. With `C` classes, LDA can produce at most `C - 1` discriminant dimensions (also limited by the number of features).

Unlike PCA, use `fit(X, y)`: labels are required. The plot below is for exploration; evaluate any downstream model with a proper train/test split and fit preprocessing only on training data.""")
code("""if USE_WINE_EXAMPLE:
    lda = make_pipeline(StandardScaler(), LinearDiscriminantAnalysis(n_components=2))
    X_real_lda = lda.fit_transform(X_real, y_real)
    print("LDA output shape:", X_real_lda.shape)
    plt.figure(figsize=(7, 5))
    scatter = plt.scatter(X_real_lda[:, 0], X_real_lda[:, 1], c=y_real, cmap="viridis", alpha=0.8)
    plt.xlabel("LD1")
    plt.ylabel("LD2")
    plt.title("Wine dataset: supervised LDA projection")
    plt.legend(*scatter.legend_elements(), title="Cultivar")
    plt.show()
""")
md("""## 8. t-SNE: nonlinear neighborhood visualization

t-SNE tries to place nearby high-dimensional observations near one another in a low-dimensional map. It is unsupervised (`X` only), often useful for exploratory 2D/3D plots, and can be sensitive to perplexity, random seed, and sample size. Distances between separate clusters and the apparent cluster sizes can be misleading. Do not interpret the axes as original features.

We standardize first and use a small dataset for a quick run. Perplexity must be less than the number of samples.""")
code("""if USE_WINE_EXAMPLE:
    X_real_scaled = StandardScaler().fit_transform(X_real)
    tsne = TSNE(n_components=2, perplexity=30, init="pca", learning_rate="auto", random_state=SEED)
    X_real_tsne = tsne.fit_transform(X_real_scaled)
    plt.figure(figsize=(7, 5))
    scatter = plt.scatter(X_real_tsne[:, 0], X_real_tsne[:, 1], c=y_real, cmap="viridis", alpha=0.8)
    plt.xlabel("t-SNE 1 (arbitrary units)")
    plt.ylabel("t-SNE 2 (arbitrary units)")
    plt.title("Wine dataset: t-SNE visualization")
    plt.legend(*scatter.legend_elements(), title="Cultivar")
    plt.show()
""")
md("""## 9. Quick comparison

| Method | Uses labels? | Mapping | Common use | Key caution |
|---|---|---|---|---|
| PCA | No | Linear | Compression, denoising, visualization, decorrelation | Largest variance may not be most useful for a target |
| LDA | Yes | Linear | Class separation, supervised projection | Needs labels; at most `classes - 1` components |
| t-SNE | No | Nonlinear | Exploratory neighborhood visualization | Global distances/cluster sizes are unreliable; embeddings vary with settings |

PCA and LDA can transform new rows after fitting. Standard t-SNE in scikit-learn is primarily a visualization tool and does not provide a general `transform` for new unseen samples.""")
md("""## 10. Interpretation checklist

When you report a dimensionality-reduction result, state:
1. Which features were used and whether they were standardized.
2. Whether the method used labels (PCA/t-SNE: no; LDA: yes).
3. How many output dimensions were retained and why.
4. For PCA, variance explained per component and cumulatively.
5. What a plot supports—and what it cannot establish. PCA axes are weighted feature combinations; t-SNE axes have no direct physical meaning.
6. For predictive work, how you prevented leakage and evaluated performance on held-out data.

**Common mistakes:** fitting a scaler on all data before a train/test split; using PCA as if it selects original features; assuming PC signs have a fixed meaning; choosing components only by a variance threshold without checking the task; treating t-SNE's 2D distances as exact high-dimensional distances; and using label-informed LDA before evaluating on held-out data.""")
md("""## 11. Common exam / practical questions

Try answering before reading the short key below.

1. Why is standardization commonly done before PCA?
2. What does `explained_variance_ratio_[0]` mean?
3. What is the shape and meaning of `components_` in scikit-learn PCA?
4. Why can PCA reduce dimensions without using the target labels?
5. What does `inverse_transform` do after retaining only two components?
6. Which is supervised: PCA, LDA, or t-SNE? How many LDA dimensions are possible for 4 classes?
7. Why should a t-SNE plot not be treated as proof of well-separated clusters?
8. In a prediction workflow, where should the scaler and PCA be fitted?

### Short answer key
1. To stop larger-scale features from dominating variance just because of units.
2. The fraction of total feature variance represented by the first PC.
3. Rows are principal axes; columns map to original features. Shape is `(n_components, n_features)`.
4. It finds directions of feature variation without referring to a target.
5. It reconstructs an approximation in the original feature space; discarded information is lost.
6. LDA is supervised. Four classes allow at most three discriminant dimensions.
7. The embedding emphasizes local neighborhoods and can distort global geometry; settings also affect the result.
8. Fit them using training data only, ideally inside a pipeline; apply the fitted transformations to held-out data.""")
md("""## 12. Exercises

1. Change the synthetic data to 2, 4, and 8 features. How does the variance captured by the first two PCs change?
2. For the Wine data, find how many PCs are needed to retain at least 95% of variance. Plot cumulative variance.
3. Reconstruct standardized Wine features from 2, 5, and 10 PCs. Compare reconstruction MSE.
4. Sort PCA loadings by absolute value for PC1 and PC2. Which original features contribute most? Does that match the apparent class separation?
5. Try different t-SNE perplexities (for example 5, 15, and 40) with a fixed seed. What changes? Repeat with another seed.
6. Make a train/test split and compare a classifier with and without PCA using a pipeline. Tune the component count on validation data, then evaluate once on the test data. Explain why the scaler and PCA must be fitted only within training folds.
7. Explain why PCA is not equivalent to choosing the two most correlated features with the label.

**End of notebook.** Re-run cells from the top after changing a dataset or parameter so that fitted objects stay in sync.""")

nb = {
    "cells": cells,
    "metadata": {
        "colab": {"provenance": []},
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.x"}
    },
    "nbformat": 4,
    "nbformat_minor": 5
}
out = Path("outputs/Dimensionality_Reduction_PCA_LDA_tSNE.ipynb")
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print(out.resolve())
print(f"{len(cells)} cells")
