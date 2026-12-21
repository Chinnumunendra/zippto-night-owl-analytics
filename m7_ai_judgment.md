# M7 - AI Judgment and Responsible AI



## 1. Role of AI in the Project



AI assistance was used to support Python coding, data exploration, statistical analysis, debugging and dashboard development.



AI helped with:

* Identifying data-quality issues.
* Developing data-cleaning scripts.
* Exploring night versus day performance.
* Building experiment-analysis models.
* Creating visualizations using Streamlit and Plotly.
* Interpreting statistical results and preparing business recommendations.



## 2. Independent Validation



AI-generated code and interpretations were not accepted without verification.



The following checks were performed:

* Compared raw and cleaned order counts.
* Checked duplicate order IDs and conflicting business fields.
* Validated timestamp conversions to Indian Standard Time.
* Recalculated revenue, rider costs, packaging costs and fixed store costs.
* Checked experiment group sizes and randomisation balance.
* Verified statistical significance using p-values and confidence intervals.
* Compared dashboard KPIs against independent Python analysis.



## 3. Limitations and Potential AI Errors



AI outputs can contain incorrect assumptions, coding errors and misleading interpretations.



Examples of risks identified in this project:

* Confusing delivered GMV with net GMV after refunds.
* Double-counting duplicate order rows.
* Misinterpreting a statistically insignificant conversion result.
* Treating an observed novelty pattern as proof of a novelty effect.
* Ignoring fixed night-store costs when evaluating profitability.



These risks were addressed through independent calculations and validation.



## 4. Data Privacy and Responsible AI



* Customer identifiers were used only for analytical joins.
* Personal customer information should not be exposed in public reports.
* Business recommendations should be based on validated evidence.
* AI should support, not replace, human decision-making.



## 5. Human Judgment and Business Decisions



AI can identify trends and calculate metrics, but management must decide whether to continue night operations, change store coverage or modify delivery incentives.



The project indicates that free delivery increases night-order frequency but reduces contribution per assigned customer.



Therefore, a targeted incentive strategy should be tested before a wider rollout.



## 6. Final Conclusion



AI was used as an analytical assistant throughout the project. Its outputs were checked against the underlying data, financial assumptions and statistical results.



The final business recommendations are based on validated analysis rather than AI-generated conclusions alone.



The following checks were performed independently:



- Reconciled raw and cleaned order counts.

- Verified duplicate order removal and timestamp handling.

- Recalculated revenue, rider costs and contribution margins using Python.

- Checked experiment group sizes and randomisation balance.

- Verified statistical significance using p-values and confidence intervals.

- Compared dashboard KPIs against independent Python analysis.




