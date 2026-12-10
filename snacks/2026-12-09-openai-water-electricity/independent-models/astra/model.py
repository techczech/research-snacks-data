"""Rebuild results.csv. Run with Python 3 and NumPy. No network access."""
from pathlib import Path
import csv
import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 20261210
N = 400_000
Z90 = 1.6448536269514722
QUANTILES = np.array([0.05, 0.25, 0.50, 0.75, 0.95])
MODELS = [
    ("Anthropic", "Claude Fable 5.2", 8, 40),
    ("Anthropic", "Claude Opus 5.5", 4, 20),
    ("Anthropic", "Claude Sonnet 5.5", 2, 10),
    ("Anthropic", "Claude Haiku 5.5", .10, .50),
    ("OpenAI", "GPT-5.6 Sol", 5, 30),
    ("OpenAI", "GPT-5.6 Terra", 2, 12),
    ("OpenAI", "GPT-5.6 Luna", .20, 1.20),
    ("OpenAI", "GPT-6.2 Astra", 8, 40),
    ("OpenAI", "GPT-6.2 Sol", 2, 10),
    ("Google", "Gemini 4 Carbon", 4, 20),
    ("Google", "Gemini 3.5 Flash-Lite", .30, 2.50),
    ("DeepSeek", "DeepSeek-V4-Pro-0813 (peak)", 1.32, 3.96),
    ("DeepSeek", "DeepSeek-V4.1-Flash-1017 (peak)", .30, 1.20),
]


def weighted_quantiles(values, weights):
    order = np.argsort(values)
    mass = np.cumsum(weights[order])
    return np.interp(QUANTILES, mass / mass[-1], values[order])


def pack_numbers(numbers):
    return " ".join(f"{v:.5g}" for v in numbers)


def log_sd(factor):
    """Symmetric central 90% factor on a log scale."""
    return np.log(factor) / Z90


def run(seed=SEED, n=N):
    rng = np.random.default_rng(seed)
    cost_ratio = rng.lognormal(np.log(4812 / 33242), log_sd(3.5), n)
    power_odds = rng.lognormal(np.log(.05 / .95), log_sd(2.5), n)
    reference_tariff = .0977
    tariff = np.exp(rng.triangular(*np.log([.0681, reference_tariff, .2417]), n))
    # Normalise non-electricity serving cost to $1. At the reference tariff
    # power_odds is dollars of electricity per $1 of non-electricity cost.
    kwh = power_odds / reference_tariff
    wh_per_cost_dollar = 1000 * kwh / (1 + kwh * tariff)
    centre = cost_ratio * wh_per_cost_dollar
    providers = {p: rng.lognormal(0, log_sd(3), n) for p in sorted({r[0] for r in MODELS})}
    openai = centre * providers["OpenAI"]

    # Billions cancel. ARR times (31/365.25) is July proxy revenue.
    # Using annual-average daily revenue and daily messages yields the same ratio.
    arr = rng.uniform(24, 30, n)
    consumer_share = rng.triangular(.40, .50, .60, n)
    weekly_users = rng.uniform(.90, 1.00, n)
    daily_messages = weekly_users * (2.5 / .7)
    usd_per_message = arr * consumer_share / (365.25 * daily_messages)
    proxy = 2.9 / usd_per_message

    def weights(transfer=6, mapped_ratio=1, revenue=None, message_multiplier=1):
        # True API Wh/$ = physical mean / proxy revenue per message * mapping.
        # Condition on the measured log mean; integrate independent normal errors.
        # The product-wide traffic-rate, measurement, and mapping errors are global.
        sd = np.linalg.norm([log_sd(transfer), log_sd(2), log_sd(1.15)])
        projected = proxy * mapped_ratio * message_multiplier
        if revenue is not None:
            projected = projected * arr / revenue
        log_residual = np.log(openai / projected)
        return np.exp(-.5 * (log_residual / sd) ** 2)

    w = weights()
    probs = w / w.sum()
    index = rng.choice(n, n, replace=True, p=probs)
    for label, v in [("global", centre), ("OpenAI provider", openai)]:
        print(label, "prior", pack_numbers(np.quantile(v, QUANTILES)),
              "posterior", pack_numbers(weighted_quantiles(v, w)))
    print("effective sample size", w.sum()**2 / np.sum(np.square(w)))
    print("central proxy USD / message and proxy Wh / dollar (before rate and mapping error)",
          pack_numbers(np.quantile(usd_per_message, QUANTILES)),
          pack_numbers(np.quantile(proxy, QUANTILES)))
    print("central bridge-only API signal, before pooling",
          pack_numbers(np.quantile(proxy * rng.lognormal(
              0, np.linalg.norm([log_sd(6), log_sd(2), log_sd(1.15)]), n), QUANTILES)))
    for label, kw in [("mapping 1/3", {"mapped_ratio": 1/3}), ("mapping 3", {"mapped_ratio": 3}),
                      ("tight mapping", {"transfer": 2}), ("loose mapping", {"transfer": 20}),
                      ("ARR 40", {"revenue": 40}), ("double message rate", {"message_multiplier": 2})]:
        v = weights(**kw)
        print(label, "global", pack_numbers(weighted_quantiles(centre, v)),
              "OpenAI", pack_numbers(weighted_quantiles(openai, v)))

    rows = []
    compare = {}
    for provider, model, price_in, price_out in MODELS:
        model_factor = rng.lognormal(0, log_sd(4), n)
        # Conditional posterior of model_factor equals its prior, independent
        # of weighted structural/provider draws because the fleet data do not resolve models.
        fleet = centre * providers[provider]
        row = {"provider": provider, "model": model, "input_usd_per_million": price_in,
               "output_usd_per_million": price_out}
        for stage, rate in [("prior", fleet * model_factor), ("posterior", fleet[index] * model_factor)]:
            units = {"wh_per_million_output_only": price_out,
                     "wh_per_500_input_500_output": (price_in + price_out) / 2000,
                     "wh_per_500_output_only": price_out / 2000,
                     "wh_per_million_output_with_equal_input": price_in + price_out}
            q = np.quantile(rate, QUANTILES)
            for metric, dollars in units.items():
                for pct, val in zip((5, 25, 50, 75, 95), q * dollars):
                    row[f"{stage}_{metric}_p{pct:02d}"] = f"{val:.9g}"
        draw = fleet[index] * model_factor * price_out
        compare[model] = draw
        if model == "Claude Opus 5.5":
            variance = np.var(np.log(draw))
            variance_parts = {
                "structural centre": np.var(np.log(centre[index])),
                "provider": np.var(np.log(providers[provider][index])),
                "model": np.var(np.log(model_factor))}
            print("Opus posterior log variance fractions (independent except MC noise)",
                  {k: round(v / variance, 4) for k, v in variance_parts.items()})
            print("Opus twice the model log SD, Wh per M output", pack_numbers(
                np.quantile(draw * model_factor, QUANTILES)))
        rows.append(row)

    # Total-effect sensitivity on log Wh/$ for each independent input.
    # Re-pair one input while holding the draws for the others fixed.
    log_centre = np.log(centre)
    prior_var = np.var(log_centre)
    alt_kwh = rng.permutation(kwh)
    for name, alternate in [
        ("cost/revenue", rng.permutation(cost_ratio) * wh_per_cost_dollar),
        ("reference power odds", cost_ratio * 1000 * alt_kwh / (1 + alt_kwh * tariff)),
        ("tariff", cost_ratio * 1000 * kwh / (1 + kwh * rng.permutation(tariff)))]:
        print("total effect", name, np.mean((np.log(alternate) - log_centre)**2) / (2 * prior_var))
    for a, b in [("GPT-5.6 Sol", "Claude Opus 5.5"), ("Claude Opus 5.5", "Claude Haiku 5.5")]:
        ratio = compare[a] / compare[b]
        print(a, "/", b, pack_numbers(np.quantile(ratio, QUANTILES)), "P(>1)", np.mean(ratio > 1))
    for _, name, _, price_out in MODELS:
        if name in ("Claude Haiku 5.5", "GPT-5.6 Sol", "Claude Opus 5.5"):
            print("sqrt price slope at $12 pivot", name, pack_numbers(np.quantile(
                compare[name] * np.sqrt(12 / price_out), QUANTILES)))

    with (HERE / "results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    # Independent held-out DeepSeek example. Facility kW per occupied node
    # includes host, network/idle allocation and PUE in the chosen scenario.
    hours = 226.75 * 24
    for kw in (1, 4, 8, 12):
        wh = 1000 * kw * hours
        print("DeepSeek ledger", kw, "kW", wh / 562027, "Wh/$ at R1 prices;",
              wh / 168000, "Wh/M output inclusive of all input")

if __name__ == "__main__":
    run()
