# Risk Level Prediction Model Report

## Accuracy

**0.9517**

## Classification Report

```text
              precision    recall  f1-score   support

        High       0.94      0.94      0.94        16
         Low       0.97      0.91      0.94        68
      Medium       0.94      0.98      0.96       123

    accuracy                           0.95       207
   macro avg       0.95      0.94      0.95       207
weighted avg       0.95      0.95      0.95       207

```

## Feature Importance

| feature       |   importance |
|:--------------|-------------:|
| pm10          |    0.291747  |
| pm25          |    0.250643  |
| temperature   |    0.100149  |
| o3            |    0.0834149 |
| humidity      |    0.0823682 |
| wind_speed    |    0.0594639 |
| no2           |    0.0527347 |
| co            |    0.0237419 |
| precipitation |    0.02325   |
| so2           |    0.0166247 |
| cloud_cover   |    0.0158626 |