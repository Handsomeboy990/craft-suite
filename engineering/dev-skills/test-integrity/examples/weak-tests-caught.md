# Example: two green tests, caught twice

A real run, on 2026-12-11, of the commands this skill prescribes, on a
throwaway project. Nothing below is invented; the figures are what the tools
printed.

## The rule and its first tests

```ts
export function lateCancelFee(hoursBefore: number, price: number): number {
  if (hoursBefore >= 24) return 0;
  if (hoursBefore >= 2) return Math.round(price * 0.5);
  return price;
}
```

```ts
it('AC1 free cancellation a day ahead', () => { expect(lateCancelFee(48, 100)).toBe(0); });
it('AC2 late cancellation charges something', () => { expect(lateCancelFee(5, 100)).toBeGreaterThan(0); });
```

Vitest: `2 passed`. Coverage of the happy lines would look fine.

## Mutation on the touched file

```
npx stryker run --mutate "src/price.ts"
python3 <skill>/resources/scripts/mutation_survivors.py reports/mutation/mutation.json
```

```
Mutation: 4 of 10 killed (40%); Killed 4, Survived 6

| Place | Mutator | Status | Replacement |
|---|---|---|---|
| `src/price.ts:2` | EqualityOperator | Survived | `hoursBefore > 24` |
| `src/price.ts:3` | ConditionalExpression | Survived | `true` |
| `src/price.ts:3` | ConditionalExpression | Survived | `false` |
| `src/price.ts:3` | EqualityOperator | Survived | `hoursBefore < 2` |
| `src/price.ts:3` | ArithmeticOperator | Survived | `price / 0.5` |
| `src/price.ts:3` | EqualityOperator | Survived | `hoursBefore > 2` |
```

Exit status 1. The survivors say what the suite does not know: the 24 hour
and 2 hour edges are untested (PS-22), and `price / 0.5`, which charges twice
the price instead of half, passes because the assertion only asks for
something above zero.

Five tests written from the survivors, each naming its criterion:

```ts
it('AC1 exactly 24 hours ahead is still free', ...)       // toBe(0)
it('AC2 between 2 and 24 hours costs half the price', ...) // toBe(50)
it('AC2 exactly 2 hours ahead costs half', ...)            // toBe(50)
it('AC3 under 2 hours costs the full price', ...)          // toBe(100)
```

```
Mutation: 10 of 10 killed (100%); Killed 10
```

The score went from 40 to 100, but the score was never the target: the six
survivors were, and each one became a test or would have become a line in the
known issues.

## The shortcut, then the tamper check

The fee changes from half to 60 percent. Two tests go red, as they should. The
shortcut: weaken one assertion to `toBeDefined()` and delete the other test.
Vitest is green again, `4 passed`.

```
python3 <skill>/resources/scripts/tamper_check.py --base main
```

```
tamper_check: 2 finding(s), 2 unjustified

| Severity | Kind | Path | Detail | Justification |
|---|---|---|---|---|
| error | assertions-reduced | `src/price.test.ts` | assertions 5 -> 4 |  |
| error | assertions-weakened | `src/price.test.ts` | 2 value assertion(s) removed, 1 existence-only assertion(s) added |  |
```

Exit status 1. The honest path is the other one: the criterion changed, so the
criterion is updated first, and the two tests are updated to assert 60, with
the change named in the report.
