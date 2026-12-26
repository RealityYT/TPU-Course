# Optional unit: Splitting a model: speaker notes

## 1. Splitting a model




## 2. This week




## 3. Three things to split




## 4. Data parallel




## 5. Tensor parallel

This pairing, which needs one all-reduce per two layers, is the idea in Megatron-LM (Shoeybi and others, 2019).


## 6. Why the order of the two cuts matters

Partial sums may only be combined after linear steps.


## 7. Pipeline parallel

GPipe (Huang and others, 2019) splits batches into micro-batches to shorten the bubble.


## 8. Attention under tensor parallelism




## 9. Ring attention and long sequences

Liu and others, Ring Attention, 2023.


## 10. Serving: prefill and decode

Pope and others, Efficiently Scaling Transformer Inference, 2022, is the reading.


## 11. A rule for choosing




## 12. Automatic sharding

Xu and others, GSPMD, 2021.


## 13. The splitting a model lab: three strategies




## 14. Check yourself

Answer these on your own before moving on.


## 15. Sources and further reading



