---
title: "HEARTLAB: An Empirical Regression Model of State-Level Coronary Heart Disease Mortality and Its Behavioural Risk Factors, with Uncertainty-Aware Policy Simulation"
---

**[Author 1 name]**, **[Author 2 name]**, **[Author 3 name]**
[Course code and section] · [University] · [Instructor] · November 2026

# Abstract {-}

Coronary heart disease (CHD) mortality varies widely across U.S. states, and so does the prevalence of the behaviours most often linked to it. Following the empirical-model project of Gordon and Guilfoos (Section 14.3.6), we fit a multiple linear regression of the 1998 age-adjusted CHD death rate for persons aged 35 and over on four state-level risk factors (current smoking, obesity, no leisure-time exercise, and eating fewer than five servings of fruit and vegetables a day) for the 50 states and the District of Columbia. The model is implemented in Python as HEARTLAB, a tested pipeline and web application that prepares the data, estimates the regression, verifies it against an independent solution, and simulates risk-factor and cigarette-price scenarios with their uncertainty. The four factors explain 45.8% of the between-state variance (adjusted R² = 0.410; F(4, 46) = 9.70, p < 0.001). Physical inactivity has the strongest and most stable association (3.70 deaths per 100,000 per percentage point, p < 0.001), followed by obesity (6.98, p = 0.015). Smoking is positive but marginal (4.94, p = 0.047) and loses significance under heteroskedasticity-robust standard errors. Low fruit and vegetable intake has a negative partial coefficient that is no longer significant once five influential jurisdictions are removed. Leave-one-out validation gives a predicted R² of 0.331. Because a price increase can act only through the smoking coefficient, its modelled effect is small and is proportional to an assumed prevalence elasticity that the literature reviewed here does not supply: a 20% price rise under an assumed elasticity of −0.2 lowers the estimate by 4.6 deaths per 100,000 (95% CI −9.1 to −0.1). All results describe cross-sectional associations between states, not causal effects on individuals.

**CCS Concepts:** • Mathematics of computing → Regression analysis; • Computing methodologies → Modeling and simulation; • Applied computing → Health informatics.

**Keywords:** empirical modelling, multiple linear regression, coronary heart disease, behavioural risk factors, sensitivity analysis, Monte Carlo simulation, verification and validation, ecological data

# Introduction

## Background and motivation

Heart disease was the leading cause of death in the United States at the turn of the century, and much of its burden is associated with behaviours that can, in principle, be changed. Mokdad et al. [15] attributed about 435,000 U.S. deaths in 2000 to tobacco and a further large share to poor diet and physical inactivity. Ford et al. [7] estimated that roughly half of the fall in U.S. coronary deaths between 1980 and 2000 came from reductions in major risk factors and the other half from medical treatment. Both studies reason from individual-level relative risks. Public-health agencies, however, also publish the same quantities as state aggregates: a CHD death rate for each state, and the share of each state's adults who smoke, are obese, are inactive, or eat poorly. Placing these aggregates side by side raises a computational question. Across states, how strongly is the CHD death rate associated with each risk factor once the others are held fixed, and what would a model fitted to those associations estimate if the risk factors changed?

Gordon and Guilfoos [8] use this question as one of the capstone projects of their modelling and simulation text (Chapter 14, Section 14.3.6, "Empirical Model of Heart Disease Risk Factors"). Unlike the first-principles projects elsewhere in the book, whose equations come from physical or biological laws, an empirical model takes both its form and its parameters from observed data. The project asks for a multiple regression of state heart disease rates on smoking, obesity, physical inactivity and fruit and vegetable consumption, the identification of the statistically significant factors, and a simulation of how the estimated rate responds to changes in those factors, in particular to a rise in cigarette prices.

## Research problem

The problem has three parts. The first is statistical: estimate the association between the four risk factors and CHD mortality across states, and decide which associations can be distinguished from zero. The second is computational: build software that performs the estimation reproducibly, checks its own arithmetic, and turns the fitted equation into a simulator whose outputs carry their uncertainty. The third is interpretive. A cigarette-price scenario has to pass through smoking prevalence before it reaches the regression, and the published evidence on price responsiveness concerns cigarette consumption rather than prevalence [2]. That link has to be handled explicitly rather than assumed away.

## Objectives and research questions

The project had six objectives:

1. Implement the multiple linear regression specified in Section 14.3.6 for one cross-section of U.S. states.
2. Identify the statistically significant predictors at α = 0.05, and test whether those conclusions survive robust standard errors and the removal of influential observations.
3. Simulate the change in the model-estimated CHD death rate when one or several risk factors are modified, with confidence intervals.
4. Simulate a cigarette-price increase while keeping the sourced demand response separate from the assumed response of smoking prevalence.
5. Measure the sensitivity of the estimates to each input, to coefficient uncertainty and to the policy assumption.
6. Verify the code and validate the model as far as a single cross-section allows.

These objectives lead to five research questions.

- **RQ1.** How are smoking, obesity, physical inactivity and fruit and vegetable intake associated with state CHD mortality?
- **RQ2.** Which of these associations are statistically significant, and how robust are they?
- **RQ3.** How does the estimated rate change when risk factors are modified?
- **RQ4.** What change follows from a cigarette-price increase, under an explicitly stated prevalence assumption?
- **RQ5.** How sensitive are the estimates to the inputs, the coefficient uncertainty and the policy assumption?

## Related work

*Price and smoking.* Bader, Boisclair and Ferrence [2] synthesised the evidence on tobacco taxation and smoking in high-risk populations. In their introduction they cite Jha and Chaloupka [12] for the estimate that a 10% increase in the price of a pack of cigarettes reduces demand for cigarettes by about 4% in high-income countries, which corresponds to a price elasticity of demand of about −0.4. They report that youth are two to three times more price-responsive than the general population, but they do not give a general-population elasticity for smoking *prevalence*. The distinction matters here because the regression uses prevalence. A fall in consumption can come from current smokers smoking fewer cigarettes as well as from people quitting, so the demand elasticity cannot be substituted for a prevalence elasticity.

*Ecological inference.* The observations are states, not people. Robinson [16] showed that correlations computed between aggregates can differ in size, and even in sign, from the corresponding correlations between individuals. A coefficient in this model therefore describes how states with different risk-factor profiles differ in CHD mortality; it says nothing directly about how an individual's risk changes with his or her behaviour.

*Regression diagnostics and validation.* The analysis relies on established tools: the Breusch–Pagan [3] and White [21] tests for non-constant error variance, the HC3 heteroskedasticity-consistent covariance estimator of MacKinnon and White [13], the Jarque–Bera [11] and Shapiro–Wilk [19] tests for normality of residuals, Cook's distance for influence [6], and the prediction sum of squares (PRESS) for leave-one-out prediction error [1]. The distinction between *verifying* that a program computes its model correctly and *validating* that the model represents the real system follows Sargent [17].

## Contributions

This paper documents the HEARTLAB implementation and what it finds. Beyond fitting the textbook model, it:

- separates the evidence-based and assumed parts of the cigarette-price pathway, so that the assumption is visible and can be varied;
- relaxes the basic model's treatment of coefficients as exact numbers by attaching analytic confidence intervals and Monte Carlo distributions to every scenario;
- verifies the fitted coefficients and fit statistics against an independent solution; and
- reports where the conclusions are fragile, in particular the smoking and fruit and vegetable coefficients.

# Conceptual Model of the System

The system is the set of 51 U.S. jurisdictions (50 states and the District of Columbia) observed in 1998. Each jurisdiction contributes one CHD death rate and four risk-factor prevalences. The conceptual model, shown in Figure 1, treats the CHD death rate as a linear and additive function of the four prevalences plus an error term. The error term stands for everything else that differs between states and affects CHD mortality, such as residual differences in age structure, income, access to care and geography.

![HEARTLAB conceptual model. The right-hand side is the textbook regression of the CHD death rate on four behavioural risk factors. The left-hand side is the cigarette-price scenario added by HEARTLAB: component A (sourced demand elasticity) is shown for context only; component B (prevalence elasticity) is a user-set assumption; component C converts the assumed relative change in prevalence into a new smoking input. Line styles distinguish textbook, sourced, assumed and unmodelled elements.](figures/figure_01_conceptual_model.png){width=100%}

The model has three kinds of elements.

- **State variables and outputs.** The four prevalences $X_1$ to $X_4$ describe each jurisdiction's risk-factor profile. The single output is the estimated CHD death rate $\hat Y$.
- **Parameters.** The intercept and four slopes are estimated once from the 1998 cross-section and then held fixed during simulation, except in the Monte Carlo extension, where they are drawn from their estimated sampling distribution.
- **Scenario inputs.** A user changes one or more prevalences directly, or sets a cigarette-price increase and an assumed prevalence elasticity.

The price scenario sits outside the regression. Price is not one of the regression's variables, so a price change can affect the estimate only by changing the smoking input. HEARTLAB makes this pathway explicit in three components. Component A applies the sourced demand elasticity to show the expected fall in cigarette consumption. Component B applies a *prevalence* elasticity chosen by the user. Component C converts the resulting relative change in prevalence into a new value of the smoking predictor, which then passes through the fitted equation. Only components B and C influence the estimate. Component A is displayed so that a reader can see the evidence, and can see that it is not being used as if it described prevalence.

Two further features of the conceptual model deserve mention. First, the model is static: it relates same-year risk factors to same-year mortality and contains no lag between exposure and death. Second, a scenario changes one or more inputs while holding the others at their baseline values. Because the model is linear, the change in the estimate for a simultaneous scenario is the sum of the changes for each factor taken separately.

# Assumptions, Variables, and Relationships

## Data source and preparation

The dataset contains one row for each of the 50 states and the District of Columbia, with 1998 risk-factor prevalences and the 1998 CHD death rate. Its accompanying outcome definition describes the death rate as CHD mortality (ICD-9 codes 410.0–414.9), age-adjusted to the 2000 U.S. standard population, for persons aged 35 and over. Its provenance note states that it was assembled from separately published Centers for Disease Control and Prevention (CDC) tables and that it is *not* the textbook's original spreadsheet. The four prevalence measures correspond to indicators collected by the CDC's Behavioral Risk Factor Surveillance System [4], but the dataset does not record which tables or releases each column came from. We treat this as a provenance limitation (Section 6.7) rather than attribute the data to specific tables we have not seen.

The textbook warns that its spreadsheet contains label rows and a national total that must not be treated as observations. HEARTLAB's data-preparation stage handles this generally, in six steps:

1. **Header detection.** The header row is the one, among the first 40 rows, whose cells name the largest number of expected variables (at least three must match).
2. **Column mapping.** Each model variable is matched to a column by its configured name or, failing that, by keyword patterns. Ingestion stops with a message if a variable matches no column or more than one; column positions are never assumed.
3. **Row classification.** A row counts as an observation only if its label is a recognised state name or postal abbreviation, or the District of Columbia. Totals, "United States", averages, notes and blank rows are excluded, and each exclusion is recorded with its reason.
4. **Value conversion.** Numbers stored as text, percentages and thousands separators are converted; blanks and common missing-value codes are treated as missing; any other text is flagged.
5. **Plausibility checks.** Duplicate states stop the process; prevalences below 0% or above 100% raise warnings; the percentage scale is detected and reported rather than silently rescaled.
6. **Missing values.** Incomplete rows are removed listwise and the number of complete cases is reported.

On the 1998 data all 51 rows were recognised as jurisdictions, no rows were excluded, and no values were missing or non-numeric, so the regression uses all 51 observations.

## Variables

Table 1 defines the variables. All four predictors are percentages of the adult population, so each slope is measured in deaths per 100,000 per percentage point.

Table: Model variables, roles, units and definitions.

| Symbol | Variable | Role | Unit | Definition (1998) |
|:-------|:------------|:----------|:---------|:-----------------------|
| $Y$ | CHD death rate | Dependent | deaths per 100,000 | CHD mortality, ICD-9 410.0–414.9, age-adjusted to the 2000 standard, ages 35+ |
| $X_1$ | Current smoking | Predictor; policy input | % of adults | Adults who currently smoke cigarettes |
| $X_2$ | Obesity | Predictor | % of adults | Adults with body mass index ≥ 30 |
| $X_3$ | No leisure-time exercise | Predictor | % of adults | Adults reporting no leisure-time physical activity |
| $X_4$ | Low fruit and vegetable intake | Predictor | % of adults | Adults eating fewer than five servings a day |
| $\%\Delta P$ | Cigarette price increase | Scenario input | % | User-set, 0 to 100 |
| $E_d$ | Price elasticity of demand | Sourced constant | dimensionless | −0.4 [2, 12] |
| $E_s$ | Price elasticity of prevalence | Assumption | dimensionless | User-set, −1 to 0 (default 0) |

$X_4$ measures *inadequate* intake. The textbook describes this variable as fruit and vegetable consumption, but in this dataset a higher value means a worse diet, so the plausible direction of its association with CHD mortality is positive.

Table 2 summarises the data. The CHD death rate ranges from 208.1 per 100,000 in New Mexico to 440.6 in New York, a ratio of more than two to one. Inactivity is the most dispersed predictor, from 17.1% to 51.3%. The maximum belongs to Arizona, which also has the highest share of adults with low fruit and vegetable intake (90.9%).

Table: Descriptive statistics, n = 51 jurisdictions.

| Variable | Mean | SD | Min | Median | Max |
|:------------------------|-----:|-----:|-----:|-----:|-----:|
| CHD deaths per 100,000 ($Y$) | 311.36 | 56.57 | 208.1 | 308.2 | 440.6 |
| Current smoking, % ($X_1$) | 23.21 | 2.97 | 14.2 | 22.9 | 30.8 |
| Obesity, % ($X_2$) | 18.11 | 2.50 | 13.1 | 18.3 | 23.9 |
| No leisure-time exercise, % ($X_3$) | 28.81 | 7.21 | 17.1 | 27.7 | 51.3 |
| Low fruit/vegetable intake, % ($X_4$) | 76.53 | 4.53 | 68.1 | 76.2 | 90.9 |

Figure 2 shows the bivariate relationships, and Table 3 gives the full correlation matrix. Smoking, obesity and inactivity each have a moderate positive correlation with the CHD rate (r = 0.46, 0.47 and 0.50; all p < 0.001). Low fruit and vegetable intake has a weak, non-significant correlation (r = 0.16, p = 0.28). Among the predictors, the largest correlation is between inactivity and low fruit and vegetable intake (0.53), followed by smoking and obesity (0.43). These correlations are not large enough to cause serious collinearity, but the first of them matters for the interpretation of $X_4$ in Section 5.2.

![CHD death rate against each risk factor across the 51 jurisdictions, with ordinary least-squares lines and Pearson correlations. Labelled points are discussed in the text. Arizona (AZ) lies far to the right in panels (c) and (d).](figures/figure_02_bivariate_relationships.png){width=100%}

Table: Pearson correlation matrix, n = 51.

| | $Y$ | $X_1$ | $X_2$ | $X_3$ | $X_4$ |
|:--|--:|--:|--:|--:|--:|
| CHD death rate ($Y$) | 1 | 0.463 | 0.466 | 0.498 | 0.155 |
| Smoking ($X_1$) | | 1 | 0.431 | 0.349 | 0.350 |
| Obesity ($X_2$) | | | 1 | 0.251 | 0.270 |
| Inactivity ($X_3$) | | | | 1 | 0.528 |
| Low fruit/veg ($X_4$) | | | | | 1 |

## Equations

**Regression model.** For jurisdiction $i = 1, \dots, n$ with $n = 51$,

$$Y_i = \beta_0 + \beta_1 X_{1i} + \beta_2 X_{2i} + \beta_3 X_{3i} + \beta_4 X_{4i} + \varepsilon_i\text{EQNUM1}$$

where $\beta_0$ is the intercept, $\beta_j$ is the expected difference in CHD deaths per 100,000 between two jurisdictions that differ by one percentage point in $X_j$ and are equal in the other three predictors, and $\varepsilon_i$ is the error, assumed to have mean zero and constant variance $\sigma^2$.

**Estimation.** Let $\mathbf{X}$ be the $n \times (k+1)$ design matrix, a column of ones followed by the $k = 4$ predictors, and $\mathbf{y}$ the vector of death rates. The ordinary least-squares (OLS) estimator and its estimated covariance matrix are

$$\hat{\boldsymbol\beta} = (\mathbf{X}^\top\mathbf{X})^{-1}\mathbf{X}^\top\mathbf{y},\quad \widehat{\text{Cov}}(\hat{\boldsymbol\beta}) = s^2(\mathbf{X}^\top\mathbf{X})^{-1},\quad s^2 = \frac{\mathbf{e}^\top\mathbf{e}}{n-k-1}\text{EQNUM2}$$

with residual vector $\mathbf{e} = \mathbf{y} - \mathbf{X}\hat{\boldsymbol\beta}$. Each coefficient is tested against $H_0\colon \beta_j = 0$ with $t_j = \hat\beta_j / \text{SE}(\hat\beta_j)$ on $n-k-1 = 46$ degrees of freedom, and a 95% confidence interval is $\hat\beta_j \pm t_{0.975,46}\,\text{SE}(\hat\beta_j)$ with $t_{0.975,46} = 2.013$.

**Standardized coefficients.** To compare predictors measured on different spreads, each slope is also expressed as $\beta_j^* = \hat\beta_j\, s_{X_j} / s_Y$, the change in $Y$, in standard deviations, per standard deviation of $X_j$.

**Scenario estimate and difference.** For an input vector $\mathbf{x} = (1, x_1, x_2, x_3, x_4)^\top$ the estimate is $\hat Y(\mathbf{x}) = \mathbf{x}^\top\hat{\boldsymbol\beta}$. For a baseline $\mathbf{x}_b$ and a scenario $\mathbf{x}_s$, with $\mathbf{d} = \mathbf{x}_s - \mathbf{x}_b$,

$$\Delta\hat Y = \mathbf{d}^\top\hat{\boldsymbol\beta},\quad \text{SE}(\Delta\hat Y) = \sqrt{\mathbf{d}^\top\,\widehat{\text{Cov}}(\hat{\boldsymbol\beta})\,\mathbf{d}},\quad \Delta\hat Y \pm t_{0.975,\,46}\,\text{SE}(\Delta\hat Y)\text{EQNUM3}$$

Because the intercept cancels in $\mathbf{d}$, the interval for a difference is narrower than the intervals for the two estimates it compares.

**Price pathway.** Component A gives the sourced change in demand, and component B the assumed change in prevalence $S$:

$$\%\Delta Q = E_d\cdot\%\Delta P,\quad \%\Delta S = E_s\cdot\%\Delta P,\quad S' = S\,(1 + \%\Delta S/100)\text{EQNUM4}$$

Component C substitutes $S'$ for $X_1$ in Equation (3), giving $\mathbf{d} = (0,\, S' - S,\, 0,\, 0,\, 0)^\top$ and therefore

$$\Delta\hat Y_{\text{price}} = \hat\beta_1\,(S' - S) = \hat\beta_1\, S\, E_s\, \frac{\%\Delta P}{100}\text{EQNUM5}$$

Equation (5) shows the structure of every policy result: it is the product of the fitted smoking coefficient, the baseline prevalence, and the product $E_s \cdot \%\Delta P$. A 20% price rise with $E_s = -0.2$ and a 10% rise with $E_s = -0.4$ therefore give identical estimates.

**Fit statistics.** The coefficient of determination, its adjusted form and the overall F statistic on $(k,\, n-k-1)$ degrees of freedom are

$$R^2 = 1 - \frac{\text{SSE}}{\text{SST}},\quad \bar R^2 = 1 - (1 - R^2)\frac{n-1}{n-k-1},\quad F = \frac{R^2/k}{(1-R^2)/(n-k-1)}\text{EQNUM6}$$

where SSE is the residual sum of squares and SST the total sum of squares about the mean.

## Diagnostic and validation measures

The following quantities are used in Section 6. The leverage of jurisdiction $i$ is the diagonal element $h_{ii}$ of the hat matrix $\mathbf{H} = \mathbf{X}(\mathbf{X}^\top\mathbf{X})^{-1}\mathbf{X}^\top$; it measures how unusual the jurisdiction's predictor values are. The externally studentized residual $t_i$ divides $e_i$ by an estimate of its standard error computed without jurisdiction $i$. Cook's distance [6] combines the two into a single measure of how much the fitted coefficients would move if jurisdiction $i$ were deleted:

$$D_i = \frac{e_i^2}{(k+1)\,s^2}\,\frac{h_{ii}}{(1-h_{ii})^2}\text{EQNUM7}$$

We flag $D_i > 4/n$, $h_{ii} > 2(k+1)/n$ and $|t_i| > 2.5$. Collinearity is measured by the variance inflation factor $\text{VIF}_j = 1/(1 - R_j^2)$, where $R_j^2$ comes from regressing $X_j$ on the other three predictors. The HC3 covariance estimator [13] replaces $s^2$ in Equation (2) with a weighting of each squared residual by $(1-h_{ii})^{-2}$, which remains valid when the error variance differs between jurisdictions. For leave-one-out validation, the prediction error for jurisdiction $i$ when it is excluded from the fit is

$$e_{(i)} = \frac{e_i}{1 - h_{ii}},\quad \text{PRESS} = \sum_{i=1}^{n} e_{(i)}^2,\quad R^2_{\text{pred}} = 1 - \frac{\text{PRESS}}{\text{SST}}\text{EQNUM8}$$

This identity allows exact leave-one-out errors without refitting the model 51 times [1].

## Assumptions

Table 4 lists the assumptions, where each comes from, and how the implementation examines or relaxes it.

Table: Model assumptions and how each is handled.

| # | Assumption | Origin | Examined or relaxed by |
|:--|:--------------|:-------|:-----------------|
| A1 | $Y$ is linear and additive in $X_1$ to $X_4$ | Textbook | Observed-against-fitted and residual plots |
| A2 | Errors have constant variance | OLS | Breusch–Pagan and White tests; HC3 standard errors |
| A3 | Errors are approximately normal | OLS (exact t and F inference) | Jarque–Bera and Shapiro–Wilk tests; Q–Q plot |
| A4 | Predictors are not strongly collinear | OLS | Variance inflation factors |
| A5 | No single jurisdiction drives the fit | OLS | Cook's distance, leverage, studentized residuals; refit without influential points |
| A6 | Coefficients are known exactly when simulating | Basic model | **Relaxed:** analytic intervals (Eq. 3) and Monte Carlo draws from the coefficient covariance |
| A7 | Price affects CHD only through smoking prevalence | Scenario design | Stated explicitly; component C |
| A8 | Prevalence responds as $E_s\cdot\%\Delta P$ | Assumption | **Relaxed:** user-set $E_s$, policy grid, $E_s$ drawn as uniform in Monte Carlo |
| A9 | Unchanged factors stay at baseline | Scenario design | Several factors can be changed together |
| A10 | Cross-state associations apply to change within a state | Ecological and causal | Not testable with one cross-section; a limitation |
| A11 | Jurisdictions are equally weighted | Implementation | Unweighted OLS; documented |
| A12 | Missing values are removed listwise | Implementation | No values were missing in the 1998 data |

# Python Program Code

## Architecture

HEARTLAB is written in Python 3 and keeps the statistical work separate from the presentation layer. Figure 3 shows the computational workflow. Each of the five stages is a separate module, and a single engine coordinates them for both a batch analysis and an interactive web application. The web interface sends the user's inputs to a statistical backend and draws the values it returns; it performs no statistical calculation itself. Statistical routines come from statsmodels [18], NumPy [9], SciPy [20] and pandas [14]; figures are drawn with Matplotlib [10].

![Computational workflow of HEARTLAB. Each box is one stage of the pipeline, with its main operations and its output. The same engine produced every number in this paper and drives the interactive simulator.](figures/figure_03_computational_workflow.png){width=100%}

## Estimation

The regression is fitted by OLS on a design matrix with an explicit constant column. The fitted object supplies the coefficients, standard errors, t statistics, p-values, confidence intervals, R², the F test, AIC and BIC. HC3 standard errors are obtained from the same fit. A separate routine solves the normal equations directly with NumPy so that the library result can be checked independently (Section 6.1).

```python
def fit_ols(data, predictors=None, name="full"):
    predictors = list(predictors or PREDICTORS)
    X = sm.add_constant(data[predictors].astype(float), has_constant="add")
    y = data[DEPENDENT].astype(float)
    return FittedModel(name, predictors, sm.OLS(y, X).fit(), data)

def normal_equation(data, predictors):
    X = np.column_stack([np.ones(len(data))] + [data[p].to_numpy(float) for p in predictors])
    y = data[DEPENDENT].to_numpy(float)
    return np.linalg.solve(X.T @ X, X.T @ y)
```

HEARTLAB also runs backward elimination, repeatedly dropping the predictor with the largest p-value above 0.05 and refitting. The reduced model is reported alongside the full model, never in place of it, because p-values after data-driven selection are optimistic.

## Scenario simulation

Equation (3) is implemented directly. The baseline is either the unweighted mean of the 51 jurisdictions or the observed values of one chosen state. For the mean baseline, an OLS property guarantees that $\hat Y(\bar{\mathbf{x}}) = \bar y$.

```python
def difference(m, x_base, x_new, alpha=0.05):
    d = m.design(x_new) - m.design(x_base)
    delta = float(d @ m.params.values)
    se = float(np.sqrt(max(d @ m.cov.values @ d, 0.0)))
    tcrit = float(stats.t.ppf(1 - alpha / 2, m.result.df_resid))
    return {"delta": delta, "std_error": se,
            "ci_low": delta - tcrit * se, "ci_high": delta + tcrit * se}
```

Components A and B of the price pathway are kept as separate functions so that the demand elasticity can never be used as the prevalence elasticity by accident.

```python
DEMAND_ELASTICITY = -0.4          # Bader et al. (2011), citing Jha and Chaloupka (1999)

def demand_response(price_pct, elasticity=DEMAND_ELASTICITY):
    return elasticity * price_pct                     # component A (sourced)

def prevalence_response(price_pct, prevalence_elasticity):
    return prevalence_elasticity * price_pct          # component B (assumption)

def apply_prevalence_change(smoking_base, pct_change):
    return smoking_base * (1.0 + pct_change / 100.0)  # component C
```

Inputs are validated before any calculation, as summarised in Table 5. Values outside the observed range are not clamped, because doing so would silently change the scenario; they are computed and labelled as extrapolations instead.

Table: Input validation rules applied by the simulator.

| Input | Rejected | Accepted with a warning |
|:-------------|:--------------------|:--------------------|
| Risk-factor prevalence | Below 0% or above 100%; non-numeric or non-finite | Outside the observed state range (extrapolation) |
| Price increase $\%\Delta P$ | Below 0% or above 100% | None |
| Prevalence elasticity $E_s$ | Below −1 or above 0 | None |

## Monte Carlo extension

To relax assumption A6, and optionally A8, the simulator propagates uncertainty by simulation:

1. Draw $B = 5{,}000$ coefficient vectors $\boldsymbol\beta^{(b)} \sim \mathcal{N}\big(\hat{\boldsymbol\beta},\, \widehat{\text{Cov}}(\hat{\boldsymbol\beta})\big)$ from a generator with a fixed seed (20171).
2. If the elasticity is treated as uncertain, draw $E_s^{(b)}$ uniformly from a user-chosen range and recompute the smoking input $S'^{(b)}$ with Equation (4).
3. Compute $\Delta\hat Y^{(b)} = (\mathbf{x}_s^{(b)} - \mathbf{x}_b)^\top\boldsymbol\beta^{(b)}$ for each draw.
4. Report the mean, standard deviation, the 2.5th, 50th and 97.5th percentiles, and the share of draws with $\Delta\hat Y^{(b)} < 0$.

Because the seed is fixed, identical inputs always return identical Monte Carlo summaries.

## Sensitivity analysis

Three structured grids are produced rather than arbitrary trial runs:

- **One-at-a-time:** each predictor is shifted by ±0.5, ±1 and ±2 standard deviations and by ±1, ±2 and ±5 percentage points, with the others at baseline.
- **Tornado:** each predictor is set to its baseline minus and plus one standard deviation, and the predictors are ranked by the resulting swing in $\hat Y$.
- **Policy grid:** every combination of $\%\Delta P \in \{5, 10, 15, 20, 25, 50\}$ and $E_s \in \{0, -0.1, -0.2, -0.3, -0.4\}$. The elasticity range runs from "no prevalence response" to "prevalence falls as fast as total demand", which is a generous upper bound rather than an estimate.

## Testing and reproducibility

An automated test suite checks the software against synthetic data generated from a known linear model, alongside the real dataset (Section 6.1). Every number in this paper was regenerated from the raw data for this paper, through the project's own modules rather than a separate reimplementation, and matched the project's stored results to floating-point rounding (largest relative difference about $10^{-14}$). Appendix A lists the computational environment.

# Discussion of Results

## Fitted model

The fitted equation is

$$\hat Y = 219.95 + 4.940\,X_1 + 6.977\,X_2 + 3.702\,X_3 - 3.348\,X_4\text{EQNUM9}$$

The model explains 45.8% of the between-state variance in CHD mortality ($R^2 = 0.458$, adjusted $R^2 = 0.410$). The overall F test rejects the hypothesis that all four slopes are zero ($F(4, 46) = 9.70$, $p < 0.001$). The residual standard error is 43.4 deaths per 100,000, about 14% of the mean rate, and the information criteria are AIC = 534.1 and BIC = 543.8. Table 6 gives the estimates with classical and HC3 inference, and Figure 4 compares the predictors on a standardized scale.

Table: Full-model OLS estimates (n = 51; 46 residual degrees of freedom). $\beta^*$ is the standardized coefficient; p (HC3) uses heteroskedasticity-consistent standard errors.

| Term | Estimate | SE | t | p | 95% CI | p (HC3) | $\beta^*$ |
|:-----------|----:|----:|---:|----:|:-------:|----:|---:|
| Intercept | 219.948 | 112.829 | 1.95 | 0.057 | −7.16, 447.06 | 0.058 | n/a |
| Smoking ($X_1$) | 4.940 | 2.414 | 2.05 | 0.047 | 0.08, 9.80 | 0.108 | 0.259 |
| Obesity ($X_2$) | 6.977 | 2.757 | 2.53 | 0.015 | 1.43, 12.53 | 0.043 | 0.308 |
| Inactivity ($X_3$) | 3.702 | 1.027 | 3.61 | < 0.001 | 1.64, 5.77 | 0.002 | 0.472 |
| Low fruit/veg ($X_4$) | −3.348 | 1.640 | −2.04 | 0.047 | −6.65, −0.05 | 0.032 | −0.268 |

![Standardized coefficients with 95% confidence intervals from classical OLS standard errors (blue) and HC3 heteroskedasticity-consistent standard errors (grey). The right-hand column gives the unstandardized estimate and both p-values.](figures/figure_04_coefficients.png){width=100%}

## Interpretation of the coefficients

All four predictors are significant at α = 0.05 under classical standard errors, so backward elimination removes none of them and the reduced model coincides with the full model. That headline hides real differences in how firm each association is.

**Physical inactivity** has the largest and most stable association. Holding the other three factors fixed, a jurisdiction where one percentage point more adults report no leisure-time exercise has on average 3.70 more CHD deaths per 100,000 (95% CI 1.64 to 5.77). Its standardized coefficient (0.47) is the largest of the four, it is significant under HC3 errors (p = 0.002), and, as Section 6.5 shows, it changes little when influential jurisdictions are removed.

**Obesity** is the second strongest: +6.98 deaths per 100,000 per percentage point ($\beta^* = 0.31$). Its per-point slope is larger than inactivity's because obesity varies much less between states (SD 2.5 points against 7.2), so a one-point difference in obesity is a relatively larger difference. It remains significant under HC3 errors (p = 0.043).

**Smoking** is positive, +4.94 per percentage point, but only marginally significant (p = 0.047). The lower confidence limit, 0.08, is close to zero, and with HC3 errors the p-value rises to 0.108. The association points in the expected direction, but these data cannot pin down its size with any precision. This has a direct consequence for the price scenarios: they act only through this coefficient (Equation 5), so they inherit its imprecision.

**Low fruit and vegetable intake** has a *negative* partial coefficient (−3.35, p = 0.047), the opposite of the plausible direction, even though its simple correlation with CHD mortality is positive (0.16). This pattern, in which a predictor's sign reverses once a correlated predictor enters the model, is characteristic of statistical suppression [5]. Here $X_4$ is correlated 0.53 with inactivity, and much of its positive association with CHD mortality is shared with inactivity. Once inactivity is held fixed, the variation in $X_4$ that remains is weakly and negatively associated with mortality. We read this as a property of the fitted equation and of these 51 aggregates, not as evidence that a poorer diet protects against heart disease. HEARTLAB's sign check flags the disagreement, and Section 6.5 shows that the coefficient is also not robust to the removal of influential jurisdictions.

The intercept (219.9) is the estimate for a hypothetical state with all four prevalences at zero, far outside the data, and has no substantive interpretation. The four factors together leave 54% of the between-state variance unexplained; the remainder reflects factors outside the model and noise.

## Risk-factor scenarios

Because the model is linear, a scenario that changes one predictor by $\Delta x_j$ changes the estimate by exactly $\hat\beta_j\,\Delta x_j$, and simultaneous changes add. Table 7 reports two standard scenario sizes at the mean baseline ($\hat Y = 311.36$, 95% CI 299.12 to 323.60). A one-percentage-point reduction is the natural policy unit; a one-standard-deviation reduction is the more comparable unit across predictors, because it reflects how much each factor actually varies between states.

Table: Change in the estimated CHD death rate (deaths per 100,000) when one predictor is reduced and the others stay at the state mean; 95% CI in brackets.

| Predictor | Reduction of 1 percentage point | Size of 1 SD (points) | Reduction of 1 SD |
|:------------------|:-----------------:|:----:|:-----------------:|
| Smoking ($X_1$) | −4.94 [−9.80, −0.08] | 2.97 | −14.67 [−29.11, −0.24] |
| Obesity ($X_2$) | −6.98 [−12.53, −1.43] | 2.50 | −17.44 [−31.31, −3.57] |
| Inactivity ($X_3$) | −3.70 [−5.77, −1.64] | 7.21 | −26.71 [−41.62, −11.80] |
| Low fruit/veg ($X_4$) | +3.35 [+0.05, +6.65] | 4.53 | +15.18 [+0.22, +30.13] |

Reducing inactivity by one standard deviation produces the largest and most precisely estimated change. The smoking interval only just excludes zero. The positive entries for $X_4$ follow mechanically from its negative coefficient and should not be read as a prediction that improving diets would raise mortality.

As an example of a combined scenario, a 20% cigarette-price rise with $E_s = -0.2$ (which moves smoking from 23.21% to 22.28%) together with a reduction in obesity from 18.11% to 16.00% moves the mean-baseline estimate from 311.4 to 292.1, a change of −19.3 deaths per 100,000 (95% CI −30.2 to −8.4). Of this, −4.6 comes from the smoking change and −14.7 from the obesity change. The obesity change dominates because the assumed fall in smoking prevalence is less than one percentage point while the obesity change is more than two.

## Cigarette-price scenarios

Table 8 reports the policy grid at the mean baseline. With the default $E_s = 0$, no price change alters the estimate: the model has no route from price to mortality other than prevalence. For the central example, a 20% rise with $E_s = -0.2$, prevalence falls by 4% in relative terms (0.93 percentage points) and the estimate falls by 4.59 deaths per 100,000, about 1.5% of the baseline (SE 2.24; 95% CI −9.10 to −0.07). The sourced demand response for the same price rise is −8%. It is shown in the table for comparison and plays no part in the estimate.

Table: Change in the estimated CHD death rate (deaths per 100,000) at the mean baseline, by price increase and assumed prevalence elasticity $E_s$; 95% CI in brackets. The demand column applies the sourced $E_d = -0.4$ and is not used by the model. Every entry with $E_s = 0$ is exactly zero.

| %ΔP | Demand change | $E_s = -0.1$ | $E_s = -0.2$ | $E_s = -0.4$ |
|:---:|:-----:|:--------:|:--------:|:--------:|
| 10% | −4.0% | −1.15 [−2.27, −0.02] | −2.29 [−4.55, −0.04] | −4.59 [−9.10, −0.07] |
| 20% | −8.0% | −2.29 [−4.55, −0.04] | −4.59 [−9.10, −0.07] | −9.17 [−18.20, −0.15] |
| 50% | −20.0% | −5.73 [−11.37, −0.09] | −11.47 [−22.75, −0.19] | −22.93 [−45.49, −0.37] |

Two features of these results deserve to be stated directly. First, every interval's upper limit lies just below zero. This is not a coincidence of the chosen grid: by Equation (5) every price scenario is a rescaling of $\hat\beta_1$, so each interval is the coefficient's own interval rescaled, and the coefficient's lower limit is barely above zero. Second, the size of the result is set as much by the assumption as by the price change. Doubling $E_s$ has exactly the same effect as doubling the price increase. Because the literature reviewed here offers no general-population prevalence elasticity [2], the policy results are best read as conditional statements of the form "if prevalence fell by this much, the fitted cross-state association implies this much," rather than as forecasts of what a tax would achieve.

# Validation, Analysis, and Reporting

## Verification

Verification asks whether the program computes the model it claims to compute [17]. HEARTLAB runs six analytic checks on every fit. Table 9 lists them with their results on the 1998 data; all six passed.

Table: Analytic verification checks on the fitted model.

| Check | Criterion | Result |
|:-------------------------|:-----------------|:-----------------|
| Library coefficients equal the normal-equation solution | Relative tolerance $10^{-8}$ | Largest absolute difference $2.8 \times 10^{-13}$ |
| $R^2$ equals $1 - \text{SSE}/\text{SST}$ | Difference below $10^{-8}$ | 0.4576 in both |
| F equals its closed form (Eq. 6) | Relative tolerance $10^{-6}$ | 9.702 in both |
| p-value of F matches the F distribution | Difference below $10^{-10}$ | $8.93 \times 10^{-6}$ in both |
| Residuals sum to zero | Within numerical tolerance | $2.6 \times 10^{-13}$ |
| $\hat Y$ at the predictor means equals $\bar y$ | Within numerical tolerance | 311.359 in both |

For this paper we also refitted the model with a plain NumPy least-squares solver that does not use the statistics library, and obtained identical coefficients, standard errors and $R^2$.

The project's automated test suite checks the software against synthetic data generated from a known linear model. The synthetic files deliberately include title rows, a total row, notes, missing cells and numbers stored as text, and are labelled as synthetic so that they can never be mistaken for CDC data. The tests confirm that:

- data preparation excludes the non-state rows and records the reasons;
- noise-free data return the generating coefficients to within $10^{-6}$;
- scenario differences equal $\hat\beta_j \Delta x_j$ and add across factors;
- the policy arithmetic matches Equation (4), for example a 10% rise with $E_s = -0.2$ multiplies smoking prevalence by exactly 0.98;
- invalid inputs are rejected and out-of-range inputs are flagged;
- the seeded Monte Carlo reproduces itself and agrees with the analytic mean and standard error; and
- the leave-one-out identity in Equation (8) equals 51 explicit refits.

In an independent Linux environment, 89 of the 90 statistical unit and integration tests passed. The remaining test exercises the web server and failed only because the interface assets were not present in that environment. The interface and headless-browser tests were not rerun for this paper.

## Validation by leave-one-out cross-validation

With a single cross-section there is no independent test set, so validation relies on leave-one-out cross-validation using Equation (8). HEARTLAB computes these errors exactly from the hat matrix and checks them against 51 explicit refits (largest difference $8 \times 10^{-13}$). Table 10 compares in-sample and out-of-sample accuracy.

Table: In-sample fit against leave-one-out prediction accuracy (deaths per 100,000).

| Measure | In sample | Leave-one-out |
|:---------------------------|:----------:|:----------:|
| Root-mean-square error | 41.25 | 45.80 |
| Mean absolute error | n/a | 35.51 |
| $R^2$ | 0.458 | 0.331 (predicted) |
| PRESS | n/a | 106,979 |

The model loses some accuracy out of sample, as expected with 51 observations and five parameters, but it still explains about a third of the between-state variance when predicting jurisdictions it has not seen.

A second, weaker form of validation compares coefficient signs with the direction expected from the literature. Smoking, obesity and inactivity agree with the expected positive sign; low fruit and vegetable intake does not. Agreement of signs is a plausibility check only and does not validate causal effects. A direct comparison with the textbook's reference results was not possible because the dataset is not the textbook's spreadsheet.

## Residual diagnostics

Table 11 summarises the formal tests, and Figure 5 shows the corresponding plots.

Table: Residual and collinearity diagnostics for the full model.

| Assumption | Test or measure | Statistic | p | Conclusion |
|:-----------------|:-------------------|:----------:|:----:|:------------------|
| A2 constant variance | Breusch–Pagan | LM = 0.80 | 0.94 | Not rejected |
| A2 constant variance | White | LM = 8.38 | 0.87 | Not rejected |
| A3 normal errors | Jarque–Bera | 2.22 (skew 0.07, kurtosis 4.01) | 0.33 | Not rejected |
| A3 normal errors | Shapiro–Wilk | W = 0.983 | 0.68 | Not rejected |
| A4 no collinearity | VIF | 1.26 (obesity) to 1.46 (low fruit/veg) | n/a | No concern |

None of the tests gives evidence against constant variance or normality, and the variance inflation factors are far below the levels usually taken to indicate trouble. The design matrix's condition number (1,616) is large only because the predictors are uncentred percentages; the VIFs are the relevant collinearity measure. With 51 observations these tests have limited power, so "not rejected" should not be read as "confirmed".

![Regression diagnostics. (a) Observed against fitted CHD death rates, with the identity line. (b) Q–Q plot of externally studentized residuals against the t distribution. (c) Studentized residuals against leverage; marker area is proportional to Cook's distance; dashed lines mark |t| = 2.5 and leverage 2(k+1)/n. Jurisdictions exceeding any threshold are shown in red.](figures/figure_05_diagnostics.png){width=100%}

## Influential observations

Influence is where the diagnostics do raise concerns. Table 12 lists the six jurisdictions that exceed at least one threshold.

Table: Jurisdictions exceeding at least one influence threshold (Cook's D > 0.078, leverage > 0.196, |t| > 2.5). Flagged values in bold.

| Jurisdiction | Observed | Fitted | Studentized residual | Leverage | Cook's D |
|:------------------|-----:|-----:|-----:|-----:|-----:|
| Nevada | 244.5 | 295.7 | −1.47 | **0.344** | **0.222** |
| Alaska | 212.4 | 328.0 | **−3.03** | 0.091 | **0.157** |
| Arizona | 281.2 | 304.6 | −0.76 | **0.506** | **0.120** |
| District of Columbia | 245.9 | 334.5 | −2.26 | 0.112 | **0.119** |
| New York | 440.6 | 318.0 | **+3.17** | 0.051 | **0.090** |
| Utah | 222.4 | 217.2 | +0.13 | **0.230** | 0.001 |

New York and Alaska are outliers in the response: New York's CHD rate is 123 deaths per 100,000 above the model's estimate and Alaska's 116 below it. Arizona, Nevada and Utah have high leverage, meaning their predictor values are unusual. Arizona's leverage comes from its combination of the highest inactivity (51.3%) and highest low-intake (90.9%) values with a below-average obesity rate (13.1%). Values this far from the other states could reflect real differences or a problem in how the dataset was assembled; we could not check them against the original tables. Utah has high leverage but fits well, so its Cook's distance is negligible.

## Robustness to influential observations

Because unweighted OLS lets a few jurisdictions shape the fit, we refitted the model without the five jurisdictions flagged by Cook's distance. This refit was carried out for this paper and is not part of the HEARTLAB interface. Table 13 compares the two fits.

Table: Full model against a refit excluding the five jurisdictions with Cook's D > 4/n (Alaska, Arizona, District of Columbia, Nevada, New York).

| Term | Full (n = 51) | p | Refit (n = 46) | p | Refit 95% CI |
|:------------------------------|------:|---:|------:|---:|:------:|
| Smoking ($X_1$) | 4.94 | 0.047 | 5.18 | 0.030 | 0.53, 9.83 |
| Obesity ($X_2$) | 6.98 | 0.015 | 7.70 | 0.007 | 2.21, 13.20 |
| Inactivity ($X_3$) | 3.70 | < 0.001 | 3.30 | < 0.001 | 1.43, 5.16 |
| Low fruit/veg ($X_4$) | −3.35 | 0.047 | −1.74 | 0.229 | −4.61, 1.14 |
| $R^2$ (adjusted) | 0.458 (0.410) | | 0.639 (0.604) | | |

The smoking, obesity and inactivity coefficients change by no more than about 11% and remain significant. The low fruit and vegetable coefficient roughly halves and is no longer distinguishable from zero. Its negative sign in the full model therefore depends substantially on a handful of jurisdictions, Arizona above all. The higher $R^2$ of the refit should not be read as a better model: removing the points that fit worst raises $R^2$ by construction. We keep the full model as the primary specification, because there is no external reason to discard these jurisdictions, and report the refit as a sensitivity check.

## Sensitivity and uncertainty analysis

**Tornado analysis.** Figure 6(a) ranks the predictors by how far the estimate at the mean baseline moves when each is shifted from −1 SD to +1 SD, all else fixed. Inactivity produces the largest swing (53.4 deaths per 100,000, from 284.6 to 338.1), followed by obesity (34.9), low fruit and vegetable intake (30.4, in the negative direction) and smoking (29.3). Smoking, the only factor through which the price policy acts, has the smallest one-SD swing.

**Policy grid.** Figure 6(b) plots the policy grid. The lines are straight and fan out in proportion to $E_s$, as Equation (5) requires. Even the most generous combination in the grid, a 50% price rise with prevalence responding as strongly as total demand ($E_s = -0.4$), lowers the estimate by 22.9 deaths per 100,000, about 7% of the baseline, with a confidence interval from −45.5 to −0.4.

![Sensitivity analysis at the mean baseline. (a) Estimated CHD death rate with each predictor at −1 SD and +1 SD, others fixed; numbers give the total swing. (b) Change in the estimate against price increase for four assumed prevalence elasticities; the shaded band is the 95% confidence interval for $E_s = -0.2$. The line for $E_s = 0$ coincides with the horizontal axis.](figures/figure_06_sensitivity.png){width=100%}

**Monte Carlo propagation.** Figure 7 shows the distribution of $\Delta\hat Y$ for a 20% price rise, and Table 14 summarises it.

Table: Monte Carlo summary of the change in the estimated CHD death rate for a 20% price rise (5,000 draws, seed 20171).

| Uncertainty propagated | Mean | SD | Median | 95% interval | Share of draws < 0 |
|:---------------------------|----:|----:|----:|:--------------:|----:|
| Coefficients only ($E_s = -0.2$) | −4.59 | 2.22 | −4.57 | −8.92 to −0.15 | 98.1% |
| Coefficients and $E_s \sim$ Uniform(−0.4, 0) | −4.60 | 3.66 | −3.86 | −13.07 to −0.03 | 98.1% |

With $E_s$ fixed at −0.2, the simulated interval agrees closely with the analytic interval in Table 8 (−9.10 to −0.07), which is a further check on the implementation. When $E_s$ is also treated as uncertain, the distribution becomes skewed and much wider; its standard deviation rises from 2.22 to 3.66. The share of negative draws is unchanged at 98.1%. This follows from Equation (5): with $E_s < 0$ in every draw, the sign of $\Delta\hat Y$ is set entirely by the sign of the drawn smoking coefficient, and the same seed produces the same coefficient draws in both runs. Uncertainty about $E_s$ therefore widens the range of plausible magnitudes without changing the probability that the modelled direction is a decrease.

![Monte Carlo distributions of the change in the estimated CHD death rate for a 20% cigarette-price increase (5,000 draws, seed 20171). (a) Coefficient uncertainty only, $E_s = -0.2$. (b) Coefficient uncertainty plus $E_s$ drawn from Uniform(−0.4, 0). Solid black line: median; dashed lines: 2.5th and 97.5th percentiles; red line: zero.](figures/figure_07_monte_carlo.png){width=100%}

## Limitations

1. **Ecological, cross-sectional data.** The unit of analysis is the state. The coefficients describe differences between states in 1998, not the effect of any individual's behaviour [16], and they cannot show what would happen within a state whose risk factors changed (assumption A10).
2. **Association, not causation.** The regression adjusts only for the other three measured factors. Residual age structure, income, education, health-care access and geography are omitted and may be correlated with both predictors and outcome. With about 54% of the variance unexplained, omitted factors are substantial.
3. **Data provenance.** The dataset is not the textbook's original spreadsheet but a table assembled from separate CDC publications, and it does not record which tables. Results may differ from any textbook reference answer, and Arizona's extreme values could not be checked against their source.
4. **The price elasticity of prevalence is an assumption.** The only sourced figure concerns cigarette demand [2, 12]. Every policy result is proportional to the assumed $E_s$, and the smoking coefficient it multiplies is the least robust in the model.
5. **Fragile coefficients.** The smoking coefficient is not significant under HC3 errors, and the low fruit and vegetable coefficient is not significant once influential jurisdictions are removed.
6. **Specification.** The model is linear and additive, uses one year of data, gives equal weight to small and large states, and ignores the lag between exposure and death. Scenarios outside the observed range of the data are extrapolations; the simulator flags them but does not refuse them.
7. **Not implemented.** The textbook's optional extension, rebuilding the model with 2014–2015 data, was not carried out because no comparable dataset was obtained. Such a comparison would also need to account for changes in survey definitions and in BRFSS methodology over time.

# Conclusion

Across the 50 states and the District of Columbia in 1998, four behavioural risk factors together explain about 46% of the variation in age-adjusted coronary heart disease mortality among adults aged 35 and over (RQ1). Physical inactivity has the strongest and most robust association, and obesity the second strongest; both remain significant under robust standard errors and after influential jurisdictions are removed (RQ2). Smoking is positively associated with CHD mortality, but its coefficient is imprecise and loses significance under robust errors. Low fruit and vegetable intake carries a negative partial coefficient, which is best explained as suppression by its overlap with inactivity and which is no longer significant without five influential jurisdictions.

In the simulator, risk-factor changes move the estimate in proportion to their coefficients, and simultaneous changes add (RQ3). A one-standard-deviation reduction in inactivity lowers the estimate by 26.7 deaths per 100,000, the largest effect of any single factor. A cigarette-price increase can act only through the smoking coefficient. Its modelled effect is therefore small at realistic assumptions, about −4.6 deaths per 100,000 (1.5%) for a 20% rise with an assumed prevalence elasticity of −0.2, with a confidence interval that barely excludes zero, and it scales directly with an elasticity that the literature reviewed here does not provide (RQ4). The sensitivity and Monte Carlo analyses show that the assumed elasticity governs the size of the policy result, while the uncertain smoking coefficient governs its sign (RQ5).

On the computational side, HEARTLAB implements the Section 14.3.6 model with a data pipeline that excludes non-state rows, full inference and diagnostics, analytic verification against an independent solution, leave-one-out validation, and a simulator that attaches uncertainty to every scenario. Its main design choice, keeping the sourced demand response separate from the assumed prevalence response, turns an assumption that would otherwise be hidden into an explicit, adjustable input. The most useful next steps would be to obtain the original textbook data or documented CDC source tables, to add covariates such as income and age structure, and to fit the same model to later years to see whether the associations persist.

# References {-}

[1] David M. Allen. 1974. The Relationship between Variable Selection and Data Augmentation and a Method for Prediction. *Technometrics* 16, 1 (1974), 125–127. https://doi.org/10.1080/00401706.1974.10489157

[2] Pearl Bader, David Boisclair, and Roberta Ferrence. 2011. Effects of Tobacco Taxation and Pricing on Smoking Behavior in High Risk Populations: A Knowledge Synthesis. *International Journal of Environmental Research and Public Health* 8, 11 (2011), 4118–4139. https://doi.org/10.3390/ijerph8114118

[3] T. S. Breusch and A. R. Pagan. 1979. A Simple Test for Heteroscedasticity and Random Coefficient Variation. *Econometrica* 47, 5 (1979), 1287–1294. https://doi.org/10.2307/1911963

[4] Centers for Disease Control and Prevention. n.d. Behavioral Risk Factor Surveillance System. Retrieved November 27, 2026 from https://www.cdc.gov/brfss/

[5] Anthony J. Conger. 1974. A Revised Definition for Suppressor Variables: A Guide to Their Identification and Interpretation. *Educational and Psychological Measurement* 34, 1 (1974), 35–46.

[6] R. Dennis Cook. 1977. Detection of Influential Observation in Linear Regression. *Technometrics* 19, 1 (1977), 15–18. https://doi.org/10.1080/00401706.1977.10489493

[7] Earl S. Ford, Umed A. Ajani, Janet B. Croft, Julia A. Critchley, Darwin R. Labarthe, Thomas E. Kottke, Wayne H. Giles, and Simon Capewell. 2007. Explaining the Decrease in U.S. Deaths from Coronary Disease, 1980–2000. *New England Journal of Medicine* 356, 23 (2007), 2388–2398. https://doi.org/10.1056/NEJMsa053935

[8] Steven I. Gordon and Brian Guilfoos. 2017. *Introduction to Modeling and Simulation with MATLAB® and Python*. Chapman & Hall/CRC Computational Science Series. CRC Press, Boca Raton, FL. ISBN 978-1-4987-7387-4.

[9] Charles R. Harris, K. Jarrod Millman, Stéfan J. van der Walt, et al. 2020. Array Programming with NumPy. *Nature* 585, 7825 (2020), 357–362. https://doi.org/10.1038/s41586-020-2649-2

[10] John D. Hunter. 2007. Matplotlib: A 2D Graphics Environment. *Computing in Science & Engineering* 9, 3 (2007), 90–95. https://doi.org/10.1109/MCSE.2007.55

[11] Carlos M. Jarque and Anil K. Bera. 1987. A Test for Normality of Observations and Regression Residuals. *International Statistical Review* 55, 2 (1987), 163–172.

[12] Prabhat Jha and Frank J. Chaloupka. 1999. *Curbing the Epidemic: Governments and the Economics of Tobacco Control*. The World Bank, Washington, DC.

[13] James G. MacKinnon and Halbert White. 1985. Some Heteroskedasticity-Consistent Covariance Matrix Estimators with Improved Finite Sample Properties. *Journal of Econometrics* 29, 3 (1985), 305–325. https://doi.org/10.1016/0304-4076(85)90158-7

[14] Wes McKinney. 2010. Data Structures for Statistical Computing in Python. In *Proceedings of the 9th Python in Science Conference*. 56–61. https://doi.org/10.25080/Majora-92bf1922-00a

[15] Ali H. Mokdad, James S. Marks, Donna F. Stroup, and Julie L. Gerberding. 2004. Actual Causes of Death in the United States, 2000. *JAMA* 291, 10 (2004), 1238–1245. https://doi.org/10.1001/jama.291.10.1238

[16] W. S. Robinson. 1950. Ecological Correlations and the Behavior of Individuals. *American Sociological Review* 15, 3 (1950), 351–357.

[17] Robert G. Sargent. 2013. Verification and Validation of Simulation Models. *Journal of Simulation* 7, 1 (2013), 12–24. https://doi.org/10.1057/jos.2012.20

[18] Skipper Seabold and Josef Perktold. 2010. Statsmodels: Econometric and Statistical Modeling with Python. In *Proceedings of the 9th Python in Science Conference*. 92–96. https://doi.org/10.25080/Majora-92bf1922-011

[19] S. S. Shapiro and M. B. Wilk. 1965. An Analysis of Variance Test for Normality (Complete Samples). *Biometrika* 52, 3–4 (1965), 591–611. https://doi.org/10.1093/biomet/52.3-4.591

[20] Pauli Virtanen, Ralf Gommers, Travis E. Oliphant, et al. 2020. SciPy 1.0: Fundamental Algorithms for Scientific Computing in Python. *Nature Methods* 17, 3 (2020), 261–272. https://doi.org/10.1038/s41592-019-0686-2

[21] Halbert White. 1980. A Heteroskedasticity-Consistent Covariance Matrix Estimator and a Direct Test for Heteroskedasticity. *Econometrica* 48, 4 (1980), 817–838. https://www.jstor.org/stable/1912934

# Appendix A. Computational Environment and Reproducibility {-}

Table: Settings used to produce every result in this paper.

| Item | Setting |
|:--------------------|:----------------------------|
| Language and libraries | Python 3.13; statsmodels 0.15.0; NumPy 2.5; SciPy 1.18; pandas 3.0; Matplotlib 3.11 |
| Observations | 51 jurisdictions (50 states and DC), complete cases, unweighted |
| Significance level | α = 0.05, two-sided |
| Monte Carlo | 5,000 draws, fixed seed 20171, multivariate normal coefficients |
| Influence thresholds | Cook's D > 4/n = 0.078; leverage > 2(k+1)/n = 0.196; studentized residual beyond ±2.5 |
| Verification tolerances | Coefficients $10^{-8}$ (relative); $R^2$ $10^{-8}$; F $10^{-6}$ (relative); p-value of F $10^{-10}$ |
| Figures | Drawn programmatically from the data and the fitted model; no values were entered by hand |

Because the analysis is deterministic apart from the seeded Monte Carlo, rerunning it on the same data reproduces every table and figure exactly.

# Appendix B. Group Member Contributions {-}

| Member | Responsibilities | Contributions |
|:------|:------------|:------------|
| [Name] | [e.g., data preparation and ingestion] | [to be completed by the group] |
| [Name] | [e.g., regression, diagnostics, validation] | [to be completed by the group] |
| [Name] | [e.g., simulation, web interface, paper] | [to be completed by the group] |
