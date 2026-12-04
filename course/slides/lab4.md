---
marp: true
theme: default
paginate: true
math: katex
header: "Statistical Data Analysis — Lab 4"
style: |
  section { font-size: 26px; }
  section.lead h1 { font-size: 46px; }
  code { font-size: 0.85em; }
  table { font-size: 0.8em; }
  section.tight { font-size: 22px; }
---

<!-- _class: lead -->
<!-- _paginate: false -->
# Lab 4 — Shape models, HistFactory and limits
**Statistical Data Analysis for Nuclear and Subnuclear Physics — Module 3**
G. Sirri · Hands-on sessions, 9:15–13:00

---

# Recap (5 minutes)

Discuss in pairs, then we compare:

1. Auxiliary measurement or constraint term: what is the difference, and when do you use each?
2. In the on/off model, why is the control region a data channel and not a Gaussian constraint?
3. What is a global observable? What happens to it in the fit, and in the toys?
4. A source of systematic uncertainty moves three channels. How many nuisance parameters do you need?

---

# Recap: answers

1. **Auxiliary measurement**: you have the control data, write its likelihood. **Constraint term**: you only have its result ($b_0\pm\sigma_b$), e.g. $\text{Gauss}(b_0\,|\,\beta,\sigma_b)$. The second approximates the first
2. The CR contains **observed counts**: $\text{Pois}(n_{\rm off}\,|\,\tau\beta)$ is part of the data. The Gaussian is good only for large $n_{\rm off}$: with few counts it **overstates the significance**
3. $a_j$ (e.g. $b_0$): a **proxy** for an auxiliary measurement we did not perform, taken from an external result. **Constant** in the fit (`GlobalObservables`), **re-generated** with the data in toys (`SetGlobalObservables`)
4. **One** if the source is fully correlated across the channels. In general, the **rank** of the covariance matrix: $\Sigma=AA^T$, one $\theta_k$ per non-zero eigenvalue

Today: the same ideas in a model of **event distributions** (unbinned), then of **binned templates** (histograms); and, new, **upper limits** with $\text{CL}_s$.

---

# Solutions of Lab 3 (15 minutes)

The solutions are in the `solutions` branch: [`solutions/lab3/`](../solutions/lab3), from today.

- **[A](../solutions/lab3/ex_A_solution.ipynb) — On/off with a Gaussian constraint**: the auxiliary Poisson measurement against its Gaussian approximation, and why they differ for a control region with few counts (A2, A3)
- **[B](../solutions/lab3/ex_B_solution.ipynb) — `ModelConfig` and hypothesis test**: POI, nuisance parameters, observables, global observables; reading the interval and the test of the background-only hypothesis, comparison with the counting formulae (B1–B4)
- **[C](../solutions/lab3/ex_C_solution.ipynb) — Correlated systematics**: from the covariance matrix to its rank and to the independent nuisance parameters of the model (C1–C3)

Goal: clear the open questions before moving from counting models to shape models.

---

# Today's schedule

| Time | |
|---|---|
| 9:15 | Recap and solutions of Lab 3 |
| 9:35 | Talk A: a shape model with a signal and a control region |
| 10:00 | Hands-on A: the analytic model in RooFit |
| 10:35 | **Break (10 min)** |
| 10:45 | Talk B: from the model to a result. Hands-on B: run the calculators |
| 11:10 | Talk C: from formulas to histograms, HistFactory |
| 11:35 | Hands-on C (1): templates and the HistFactory model |
| 12:05 | **Break (10 min)** |
| 12:15 | Hands-on C (2): RooFit against HistFactory |
| 12:40 | What next |
| 12:50 | Feedback questionnaire |

---

<!-- _class: lead -->
# Talk A
## A shape model with a signal and a control region

---

# From counts to distributions

In Lab 3 the data were **counts**. Today each event has a measured invariant mass $m$: the model predicts the **number of events** and their **distribution in $m$**:

$$L(\mu,\vec\theta)=\underbrace{\text{Pois}\big(n\,|\,\nu(\mu,\vec\theta)\big)\prod_{i=1}^{n} f(m_i\,|\,\mu,\vec\theta)}_{\text{extended likelihood (Lab 1)}}\;\times\;\underbrace{\prod_j c_j(a_j\,|\,\theta_j)}_{\text{constraints (Lab 3)}}$$

- $\nu$: expected number of events; $f$: normalised shape
- $a_j$: global observables, fixed numbers that stand for an auxiliary measurement we did not perform: they come from an external result (constraint terms, Lab 3)
- Today: put the extended likelihood (Lab 1) and the constraints (Lab 3) in **one** model with a signal region and a control region

---

<!-- _class: tight -->

# The signal region

A **toy example**, Higgs-like: a peak over a falling background. $m\in[100,160]$ GeV.
Signal: Gaussian at 125 GeV, width 3 GeV; background: exponential, slope $\lambda$.

$$\nu_s=\mu\,\epsilon\,N_s,\qquad \nu_b=k_b\,N_b,\qquad \nu f(m)=\nu_s f_s(m)+\nu_b f_b(m\,|\,\lambda)$$

- $N_s=100$, $N_b=2000$: **nominal** signal and background yields in the SR (constants)
- $\mu$: signal strength, the **parameter of interest**: $\mu=0$ background only, $\mu=1$ nominal signal
- $k_b$: background normalisation, **free** nuisance parameter (nominal 1), fixed by the data
- $\epsilon$: signal efficiency (nominal 1); $\lambda$: background slope (nominal $-0.030$ GeV$^{-1}$)
- `RooAddPdf`, one yield per component: extended model (Lab 1)

![bg right:35% fit](img/lab4_sr_model.png)

---

# The control region is a second channel

$k_b$ is measured in a **control region** (CR): background only, $\nu_{\rm CR}=\tau\,k_b N_b$, with $\tau=0.25$ (CR/SR background ratio). It is the on/off problem of Lab 2:

$$L=\underbrace{\text{Pois}(n_{\rm SR}\,|\,\nu_s+\nu_b)\prod_i f(m_i)}_{\text{SR: events with their mass}}\;\times\;\underbrace{\text{Pois}(n_{\rm CR}\,|\,\tau\,\nu_b)}_{\text{CR: one count}}\;\times\;\text{constraints}$$

- The CR contains **data**: it is a channel, not a constraint added by hand
- The **same** $k_b$ in both channels links them
- In RooFit: a `RooCategory` labels each event (SR or CR), and `RooSimultaneous` uses the model of its channel

```
RooSimultaneous ── "SR" → RooProdPdf(RooAddPdf(signal + background), constraints)   ┐
                └─ "CR" → RooAddPdf(flat, one yield)                                  ┘ same kb
```

---

<!-- _class: tight -->

# Constraints: as in Lab 3

The efficiency and the slope are known from external results: constraint terms, with global observables $a_\epsilon$, $a_\lambda$:

$$c_\epsilon=\text{Gauss}(a_\epsilon\,|\,\epsilon,\sigma_\epsilon),\quad a_\epsilon=1,\ \sigma_\epsilon=0.10\qquad\qquad c_\lambda=\text{Gauss}(a_\lambda\,|\,\lambda,\sigma_\lambda),\quad a_\lambda=-0.030,\ \sigma_\lambda=0.005$$

| Parameter | Role | In the likelihood |
|---|---|---|
| $\mu$ | parameter of interest | free |
| $k_b$ | nuisance | free, measured by the CR |
| $\epsilon$ | nuisance (rate of the signal) | constrained by $c_\epsilon$ |
| $\lambda$ | nuisance (**shape** of the background) | constrained by $c_\lambda$ |

New: a nuisance parameter that changes a **shape**, not only a rate. As in Lab 3, the constraints multiply the model (`RooProdPdf`): here the SR model, **once**, with `RooSimultaneous` on top (the structure HistFactory builds) and `GlobalObservables` in the fit.

---

# ModelConfig: the roles for RooStats

As in Lab 3 (Exercise B): the model does not change, `ModelConfig` tells RooStats what each variable is.

| In the model | In the code | `ModelConfig` |
|---|---|---|
| SR × constraints, and CR | `pdf` (`RooSimultaneous`) | `SetPdf` |
| $\mu$ | `mu` | `SetParametersOfInterest` |
| $k_b$, $\epsilon$, $\lambda$ | `kb`, `eps`, `slope` | `SetNuisanceParameters` |
| $m$ and the channel (SR or CR) | `m`, `chan` | `SetObservables` |
| $a_\epsilon$, $a_\lambda$ | `glob_eps`, `glob_slope` | `SetGlobalObservables` |
| $N_s$, $N_b$, $\tau$, $\sigma_\epsilon$, $\sigma_\lambda$, mass and width of the peak | constants | none |

- The category is an **observable**: each event carries its channel, as it carries its mass
- Global observables are **not** in the dataset: constant in the fit, generated again in toys

---

# Hands-on A (35 min)

Notebook: [`course/lab4/exercise.ipynb`](../lab4/exercise.ipynb), **Part A** (one notebook for the whole lab: Parts A, B, C)

1. Signal and background in the SR: yields that depend on the parameters, `RooAddPdf`
2. Control region: one channel with only the background yield (we write it together, 5 min)
3. Constraints on $\epsilon$ and $\lambda$, with their global observables
4. The SR model times the constraints, then `RooSimultaneous`: the full model
5. Toy data, fit, plot (given); workspace and `ModelConfig` (the roles above)

Every step ends with `PASS` checks.

---

# After the fit: what to look at

Cell A.6 prints $\hat\mu$, $\hat k_b$, $\hat\epsilon$, $\hat\lambda$ with their errors, and plots the SR.

| | Look at | Why |
|---|---|---|
| $\hat\mu$ | compatible with 1, the value used to generate | one toy: it fluctuates within its error |
| $\hat k_b$ | small error, about 0.02 | measured by the CR (500 events) |
| $\hat\epsilon$ | $1.00\pm0.10$: the constraint itself | the data see only the product $\mu\epsilon$ |
| $\hat\lambda$ | error about 0.001, smaller than $\sigma_\lambda=0.005$ | the 2000 SR events measure the slope better than the external result |
| plot | the curve follows the peak and the background | |

- For a constrained parameter, the **pull** $(\hat\theta-a)/\sigma$: much larger than 1 means tension between the data and the external result

---

<!-- _class: tight -->

### Key Takeaways from Hands-on A

**Statistics**
- A shape model says **how many** events and **where**: extended likelihood, one yield per component
- A control region is a **channel with data**; a shared parameter ($k_b$) carries its information to the signal region
- A nuisance parameter can change a **shape** ($\lambda$): it is constrained in the same way as a rate

**RooFit**
- `RooCategory` + `RooSimultaneous`: one model per channel, one dataset with the channel index (`Index`, `Import`)
- `RooSimultaneous` on top, the constraints in one channel (`RooProdPdf`), `GlobalObservables(...)` in `fitTo`
- `ModelConfig`: the category is an **observable**, together with $m$

---

<!-- _class: lead -->
# Talk B
## From the model to a result

---

<!-- _class: tight -->

# Three questions, three calculators

The workspace and its `ModelConfig` (Lab 3) feed the same tools:

| Question | Statement | Calculator |
|---|---|---|
| what is $\mu$? | 68 % interval | `ProfileLikelihoodCalculator(data, mc)` |
| is there a signal? | $Z_0$ of $\mu=0$ | `ProfileLikelihoodCalculator` with null $\mu=0$; `AsymptoticCalculator(data, S+B, B)` |
| how large can $\mu$ be? | upper limit, 95 % $\text{CL}_s$ | `HypoTestInverter(AsymptoticCalculator(data, B, S+B))` |

- `AsymptoticCalculator` needs two `ModelConfig`s with a **snapshot** of $\mu$: $\mu=1$ (S+B) and $\mu=0$ (B)
- **The order of the arguments is inverted** between discovery and limit: for the limit, the null hypothesis is S+B
- The test statistic changes too: `SetOneSidedDiscovery(True)` ($q_0$) for discovery, `SetOneSided(True)` ($q_\mu$) for the limit

---

<!-- _header: "Statistical Data Analysis — Lab 4 · optional: can be skipped" -->

# Why $\text{CL}_s$, and the expected limit

Test statistic $q_\mu$ (one-sided: 0 if $\hat\mu>\mu$), large for background-like data. For the observed value $q_{\rm obs}$:

$$p_{s+b}=P(q_\mu\ge q_{\rm obs}\,|\,\mu),\qquad \text{CL}_b=P(q_\mu\ge q_{\rm obs}\,|\,0),\qquad \text{CL}_s=\frac{p_{s+b}}{\text{CL}_b}$$

- $\mu$ is excluded at 95 % if $\text{CL}_s<0.05$. The limit is the largest $\mu$ with $\text{CL}_s\ge0.05$: **scan** $\mu$
- $p_{s+b}<0.05$ alone can exclude $\mu$ where the experiment has **no sensitivity**; dividing by $\text{CL}_b<1$ makes the limit conservative there
- **Expected** limit: median over background-only pseudo-experiments; bands at $\pm1\sigma$, $\pm2\sigma$
- Asymptotic formulae: fast, good for large counts. Few counts: toys (`FrequentistCalculator`)

*A. L. Read, J. Phys. G 28 (2002) 2693; Cowan, Cranmer, Gross, Vitells, [arXiv:1007.1727](https://arxiv.org/abs/1007.1727).*

---

<!-- _class: tight -->

# Hands-on B (15 min)

Notebook, **Part B**: one cell, already written. Run it (about a minute), read the results and answer:

1. Does the 68 % interval on $\mu$ contain the value used to generate the data?
2. $Z_0$ from the profile likelihood and from the asymptotic calculator: are they close? Why?
3. The observed limit is above the expected one. Why? What would you expect with background-only data?
4. Which line would you change to ask for a 90 % limit?

![bg right:40% fit](img/lab4_cls_scan.png)

---

### Key Takeaways from Hands-on B

**Statistics**
- One likelihood, three questions: **interval** (what is $\mu$), **discovery** (is $\mu=0$ excluded), **limit** (how large can $\mu$ be)
- Discovery and limit swap the null and the alternative hypothesis
- $\text{CL}_s$ protects against excluding signals the experiment cannot see; observed above expected: the data prefer a signal

**RooStats**
- `ModelConfig` + snapshots of $\mu$: the input of every calculator
- `ProfileLikelihoodCalculator`, `AsymptoticCalculator` (`SetOneSidedDiscovery` or `SetOneSided`), `HypoTestInverter` with `UseCLs(True)` and `SetFixedScan`
- `HypoTestInverterPlot(...).Draw("2CL")`: observed, expected and bands

---

<!-- _class: lead -->
# Talk C
## From formulas to histograms: HistFactory

---

# Under the hood of the LHC analyses

```
  ATLAS, CMS, LHCb analyses
          │
  analysis frameworks: CMS Combine, ATLAS HistFitter / TRExFitter, ...
          │
  HistFactory  ·  RooStats  ·  RooFit          ← what you use today
          │
  MINUIT (Minuit2)
```

- RooFit, RooStats and HistFactory are the **engines** of the statistical frameworks of the LHC experiments
- For this reason they are developed and tested continuously: new evaluation back-ends, automatic differentiation, a JSON format (HS3) for workspaces
- The same likelihood in pure Python: [`pyhf`](https://pyhf.readthedocs.io/en/v0.7.6/intro.html). ATLAS publishes full likelihoods in this format on [HEPData](https://www.hepdata.net)

---

# Why HistFactory

The analytic model needs $\nu$ and $f$ **in closed form**. In a real analysis:

- $f$ comes from a complex Monte Carlo simulation: no formula, only **histograms**
- shape **and** normalisation change with the parameters
- each systematic has its own constraint, and one source moves several samples and channels
- the finite size of the MC sample is an uncertainty too

**HistFactory** writes the likelihood from histograms ([CERN-OPEN-2012-016](https://cds.cern.ch/record/1456844/files/CERN-OPEN-2012-016.pdf)).

Today the histograms (**templates**) are extracted from the analytic model: an intermediate step, not a third model. In a real analysis they come from the simulation.

---

<!-- _class: tight -->

# From physical to standardised nuisance parameters

In Part A: $\epsilon$ with $\text{Gauss}(a_\epsilon\,|\,\epsilon,\sigma_\epsilon)$. Change the coordinate around the nominal values $\epsilon_0=1$, $\lambda_0=-0.030$ (the values of $a_\epsilon$, $a_\lambda$):

$$\epsilon=\epsilon_0\,(1+\delta_\epsilon\,\alpha_{\rm eff}),\quad \delta_\epsilon=\frac{\sigma_\epsilon}{\epsilon_0}\qquad\qquad \lambda=\lambda_0+\sigma_\lambda\,\alpha_{\rm shape}$$

$$\alpha_{\rm eff}=\frac{\epsilon/\epsilon_0-1}{\delta_\epsilon}=\frac{\epsilon-\epsilon_0}{\sigma_\epsilon}\qquad\qquad \alpha_{\rm shape}=\frac{\lambda-\lambda_0}{\sigma_\lambda}$$

Multiplicative for a rate, additive for the slope. Each constraint becomes $\text{Gauss}(0\,|\,\alpha,1)$.

- A **change of parameterisation**, not a new uncertainty model: same physics, same likelihood
- Every nuisance parameter has nominal value 0 and width 1: $\alpha=\pm1$ is a one-sigma variation, where HistFactory makes the **up/down templates**
- The inverse converts $\hat\epsilon$, $\hat\lambda$ of Part A into $\hat\alpha$ (C.4); errors are divided by $\sigma$. $\hat\alpha$ is the pull of Part A
- Not a diagonalisation (Lab 3, Exercise C): HistFactory expects **independent** nuisance parameters; correlated sources are made independent **before**, by the analyst

---

# From a continuous variation to templates

In Part A the slope varies **continuously**: $f_b(m\,|\,\lambda)\propto e^{\lambda m}$, for any $\lambda$.
HistFactory has only histograms: three templates of the background, at

$$\lambda=\lambda_0+\sigma_\lambda\,\alpha_{\rm shape},\qquad \alpha_{\rm shape}=0\ \text{(nominal)},\ +1\ \text{(up)},\ -1\ \text{(down)}$$

Between them it **interpolates** bin by bin; beyond $\pm1$ it extrapolates.

- RooFit: the exact dependence on $\lambda$. HistFactory: an approximation, good near $\alpha=0$, worse for $|\alpha|>1$
- Templates from the model: `generateBinned(..., ExpectedData(True))` at $\alpha=0,\pm1$ (C.1). From a simulation: reweight the same events in one loop, `RDataFrame.Vary` ([ROOT Team course](../../third_party/root-cpp-course-roofit/README.md))
- This is one reason why the comparison in C.4 is not exact

---

<!-- _class: tight -->

# Rate or shape: two modifiers

![h:200](img/lab4_modifiers.png)

| | `OverallSys` | `HistoSys` |
|---|---|---|
| changes | the normalisation | the content of each bin (shape, and possibly rate) |
| input | two numbers: $1\pm0.10$ | two histograms: down and up |
| today | efficiency $\epsilon$ on the signal | slope $\lambda$ of the background, same total |

---

# From the full model to the binned model

| Full model | Binned model |
|---|---|
| events $i$, marks $m_i$ | bins $b$, one histogram per **channel** $c$ |
| $\text{Pois}(n\,\vert\,\nu)\prod_i f(m_i)$ | $\prod_{c,b}\text{Pois}(n_{cb}\,\vert\,\nu_{cb})$ |
| $\nu f=\sum_k \nu_k f_k$ (components) | $\nu_{cb}=\sum_{s}\nu_{scb}$ (**samples**) |
| $f_k(m)$ analytic | $\nu^0_{scb}$: **template histogram** |
| parameters $\theta$ | free $\vec\phi$, constrained $\vec\alpha$, $\vec\gamma$ |
| constraint $c_j(a_j\vert\theta_j)$ | Gaussian ($\alpha$), Poisson ($\gamma$) |

$$L=\prod_{c,b}\text{Pois}(n_{cb}\,|\,\nu_{cb})\prod_p c_p(a_p\,|\,\alpha_p),\qquad
\nu_{scb}=\gamma_{cb}\,\phi_s\,\eta_s(\vec\alpha)\,\sigma_{scb}(\vec\alpha),\quad \sigma_{scb}(0)=\nu^0_{scb}$$

---

# Reading $\nu_{scb}$: the modifiers of our model

| Symbol | HistFactory | Effect | Constraint | Part A |
|---|---|---|---|---|
| $\phi_s$ | `NormFactor` | free scale factor | none | `mu` on the signal; `kb` on the background |
| $\eta_s(\alpha)$ | `OverallSys` | normalisation, between $1\pm\delta$ | Gaussian | $\epsilon$ → `eff` |
| $\sigma_{scb}(\alpha)$ | `HistoSys` | shape, between down/up templates | Gaussian | $\lambda$ → `shape` |
| $\gamma_{cb}$ | `StatError` | finite MC statistics, per bin | Poisson | none (optional) |

- Same name in two channels = **same parameter**: `kb` in SR and CR is the control region
- The CR is a channel with **one bin**: template $\tau N_b$, data $n_{\rm CR}$
- The constraints are built by HistFactory: `alpha_eff`, `alpha_shape`

---

# Hands-on C (30 + 25 min)

Notebook, **Part C**

1. Templates from the model (given): nominal, up/down at $\alpha_{\rm shape}=\pm1$; read the plot
2. Integrals and bin-by-bin ratios: which variation changes the rate, which the shape?
3. HistFactory model: `NormFactor`, `OverallSys`, `HistoSys`, the same `kb` in SR and CR
4. Inspect the `ModelConfig` built by HistFactory: POI, nuisance parameters, global observables

*After the break*

5. Fit, and convert $\hat\epsilon$, $\hat\lambda$ of Part A into $\hat\alpha_{\rm eff}$, $\hat\alpha_{\rm shape}$
6. The calculators of Part B on the HistFactory model: same results?

---

# Same likelihood? What can differ

| Source | Effect |
|---|---|
| events vs counts | the unbinned fit uses the position of each event: slightly smaller errors |
| interpolation | `OverallSys`, `HistoSys` interpolate between templates; the exact dependence on $\epsilon$, $\lambda$ is not the same |
| coordinates | Part A fits $\epsilon$, $\lambda$; HistFactory fits $\alpha$: convert before comparing |
| constants in the NLL | compare parameters, errors, $\Delta\text{NLL}$: not the absolute NLL |

Optional: fit the analytic model to the **binned** data, integrating the pdf in each bin (`IntegrateBins`).

---


### Key Takeaways from Hands-on C

**Statistics**
- The same likelihood can be written **with formulas or with histograms**: with templates from the same model, the results agree up to events-vs-counts and interpolation
- A systematic is a nuisance parameter; standardised, it has nominal 0 and width 1, and $\pm1$ gives the up/down templates
- **Rate** (`OverallSys`) and **shape** (`HistoSys`) are different variations

**HistFactory and RooFit**
- `Measurement`, `Channel`, `Sample`; `AddNormFactor`, `AddOverallSys`, `HistoSys`
- `MakeModelAndMeasurementFast`: a RooFit workspace with its `ModelConfig`, ready for the calculators
- The same engines run under the statistical frameworks of the LHC experiments

---

<!-- _header: "Statistical Data Analysis — Lab 4 · optional: can be skipped" -->

# Finite MC statistics

**Template** from a simulation: $\nu^0_b=\sum_{i\in b}w_i$, with uncertainty $\delta_b=\sqrt{\sum_{i\in b}w_i^2}$.

$\gamma_b$ (nominal 1) is a nuisance parameter with an auxiliary measurement:

$$c(\gamma_b)=\text{Pois}\big(m_b\,|\,\gamma_b\tau_b\big),\qquad \tau_b=m_b=(\nu^0_b/\delta_b)^2$$

It is the on/off problem of Lab 2, with the MC as control region (Barlow–Beeston).

- The analytic model has an exact shape: no $\gamma_b$. `StatError` is a systematic of the template method
- ROOT freezes $\gamma_b$ if $\delta_b/\nu^0_b<$ `RelErrorThreshold` (default 0.05), and its default constraint is Gaussian: set both, `SetStatErrorConfig(0.0, "Poisson")`

*R. Barlow, C. Beeston, Comput. Phys. Commun. 77 (1993) 219; J. Conway, [arXiv:1103.0354](https://arxiv.org/abs/1103.0354).*

---

<!-- _header: "Statistical Data Analysis — Lab 4 · optional: can be skipped" -->

# Optional material: not required for the submission

- **Finite MC statistics**: three questions at the end of the notebook (no code)
- [`optional_oscillations.ipynb`](../lab4/optional_oscillations.ipynb): a signal whose **shape and rate** depend on $(\Delta m^2,\sin^22\theta)$. HistFactory cannot express it; plain RooFit can (`RooHistFunc`, `RooWrapperPdf`, `RooFormulaVar`)
- [`optional_cms_h4l.ipynb`](../lab4/optional_cms_h4l.ipynb): HistFactory on CMS Open Data, $H\to ZZ^*\to4\ell$ ([arXiv:1207.7235](https://arxiv.org/abs/1207.7235)). Real data, simulated templates, a one-bin control region for $ZZ$
- [`course/optional/`](../optional/): ROOT Team toy with `Vary`, TMVA demo, speed test, convolution, $\text{CL}_s$ on the on/off model

---

# You have the model: now explore it

The workspace and the `ModelConfig` you built today work with all the RooStats tools:

| Tool | Question |
|---|---|
| `ProfileLikelihoodCalculator` | interval and significance from the profile likelihood |
| `AsymptoticCalculator` | hypothesis tests with the asymptotic formulae |
| `FrequentistCalculator` | hypothesis tests with toy pseudo-experiments |
| `HybridCalculator` | nuisance parameters integrated over their prior (Bayesian–frequentist hybrid) |
| `HypoTestInverter` | limits and intervals by inverting a test ($\text{CL}_s$) |
| `NeymanConstruction`, `FeldmanCousins` | frequentist intervals from a Neyman construction |
| `BayesianCalculator`, `MCMCCalculator` | Bayesian **credible** intervals: you choose the prior |

Different tools answer different questions: a credible interval is not a confidence interval.

---

<!-- _class: tight -->

# Beyond this course

Topics we did not cover, common in HEP:

- **Searches**: look-elsewhere effect (local and global significance), trials factor
- **Intervals**: Feldman–Cousins, coverage, Bayesian limits and priors
- **Measurements**: unfolding and regularisation, efficiency and acceptance corrections
- **Combinations**: correlated systematics across analyses, BLUE
- **Multivariate analysis**: classifiers, ROC curves, overtraining, systematics of ML-based selections
- **Goodness of fit**, model comparison, Bayes factors
- **Data-driven backgrounds**: sidebands, ABCD; sPlot and sWeights
- **Weighted events** and finite MC statistics in the likelihood

**Further reading**: Particle Data Group, *Review of Particle Physics*, chapter 40 *Statistics* (2026 edition), F. Takahashi et al., Int. J. Mod. Phys. A 41 (2026) 2630011, [pdg.lbl.gov/2026/reviews/rpp2026-rev-statistics.pdf](https://pdg.lbl.gov/2026/reviews/rpp2026-rev-statistics.pdf). The reference of our community, updated at every edition; see also chapter 39 *Probability*.

---

# Wrap-up and feedback

**You can now**
- write a shape model with a signal region, a control region and constrained nuisance parameters
- build the binned version from histograms and check it against the analytic one
- make statements with RooStats: interval, significance, upper limit
- read a HistFactory workspace and a published statistical model

**Submission**
- Lab 4: [`exercise.ipynb`](../lab4/exercise.ipynb), Parts A, B, C, on **Virtuale**. Everything marked *optional* is not required
- In total: 2 of 3 notebooks in each of Labs 1–3, plus the exercise of Lab 4
- The solutions of Lab 4 are published after the lab

**Now: the feedback questionnaire (10 min).** Thank you!
