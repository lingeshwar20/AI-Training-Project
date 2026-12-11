## SMART AGRICULTURE MONITORING

A five-page multimodal test document for PDF question answering, visual retrieval, hybrid search and reranking

## Smart Agriculture Monitoring Architecture

<!-- image -->

Flow chart

Outputs: crop-stress alerts · irrigation recommendations · field reports

## 1. Overview

Smart agriculture uses field sensors, satellite observations and weather information to support timely farm decisions. A monitoring platform can combine these sources to identify possible crop stress, estimate irrigation needs and help farmers prioritize field inspections. This document is a synthetic teaching example. All measurements, charts and thresholds are illustrative and must not be treated as operational agronomic advice.

## Key system components

Satellite imagery: provides repeated observations of vegetation, surface conditions and field variability.

Weather data: provides rainfall, temperature, humidity and forecast context.

Soil sensors: provide local measurements such as volumetric soil moisture.

Analytics engine: combines observations and applies rules or predictive models.

Farmer dashboard: displays maps, alerts, trends and recommended next steps.

## Suggested retrieval questions

- What are the five main components in the monitoring architecture?
- Which data sources are combined by the analytics engine?
- What is the purpose of the farmer dashboard?

## 2. Satellite observations and vegetation condition

Satellite sensors measure reflected energy in different wavelength bands. A commonly used vegetation indicator is the Normalized Difference Vegetation Index (NDVI), calculated from near-infrared (NIR) and red reflectance:

## NDVI = (NIR - Red) / (NIR + Red)

NDVI values generally range from -1 to +1. In vegetated areas, higher positive values often indicate more vigorous green vegetation, while lower values can indicate sparse vegetation, bare soil or stressed plants. Interpretation depends on crop type, season, soil background, atmospheric conditions and sensor characteristics.

Figure 1. Illustrative satellite-derived vegetation index (NDVI)

<!-- image -->

The image is a graph showing the field values for different fields. The x-axis represents the field column, while the y-axis shows the field values. The graph is titled "Field Values." The field values are shown in green and yellow squares. The field values are shown in a grid format, with each field value represented by a square. The grid is filled with a light green color, which makes the field values appear more distinct and clear.

The graph is labeled as "North Field," and it shows the field values for different fields. The field values are shown in green and yellow squares. The field values are shown in a grid format, with each field value represented by a square. The grid is filled with a light green color, which makes the field values appear more distinct and clear.

The graph is labeled as "NDV-like index (low + high)" and it is labeled as "0.8." The graph is labeled as "0.0

Bar chart

1.0

Figure 1 is an illustrative field grid, not a real satellite acquisition. Darker green areas represent higher values in the synthetic index surface. A spatial pattern can help an analyst identify zones that may deserve field inspection.

## Important limitation

A vegetation index is an indirect indicator. It does not independently diagnose a disease, nutrient deficiency or water shortage. Ground observations and additional data are required before taking action.

## Suggested retrieval questions

- Write the NDVI formula.
- What can a low positive NDVI value suggest?
- Why should NDVI not be used as a stand-alone crop diagnosis?

## 3. Weather, soil moisture and irrigation decisions

Soil moisture sensors estimate the amount of water held in soil. A single sensor represents only a limited location, so sensor placement should consider soil type, slope, crop rooting depth and irrigation layout. Weather information adds context: recent rainfall may reduce irrigation demand, while high temperature and wind can increase water loss.

## Rule-based irrigation decision workflow

<!-- image -->

Flow chart

Illustrative threshold: irrigate when soil moisture &lt; 25% and no heavy rain is expected

In this illustrative rule, the system recommends an irrigation review when soil moisture is below 25% and no heavy rain is expected. The threshold is a demonstration value only. Real thresholds vary with crop, growth stage, soil texture, sensor calibration and local management practices.

## Example sensor readings

| Field zone   | Soil moisture   | Rain forecast   | System flag        |
|--------------|-----------------|-----------------|--------------------|
| North A      | 21%             | No rain         | Review irrigation  |
| North B      | 31%             | Light rain      | Monitor            |
| South A      | 18%             | Heavy rain      | Recheck after rain |
| South B      | 27%             | No rain         | Monitor            |

## Suggested retrieval questions

- Which field zone has 18% soil moisture?
- What two conditions trigger an irrigation review in the example rule?
- Why should a sensor reading be interpreted with weather data?

## 4. Crop-condition trends and operational response

A monitoring service can summarize weekly field observations to show whether crop condition is stable, improving or deteriorating. Trend charts are useful for prioritizing inspections, but a trend alone does not establish the cause of a change. Analysts should compare the chart with rainfall, irrigation logs, field notes and image quality.

Figure 2. Example crop-condition trend over six weeks

<!-- image -->

The image is a line graph titled "Figure 2. Example Crop-Condition Trend over Six weeks." The x-axis represents the weeks, and the y-axis represents the percentage of monitored field (%) of the crop. The graph is labeled as "Healthy canopy (%)" and "Potential stress (%)."

The graph shows a trend of decline in the percentage of monitored field (%) over six weeks. The decline is shown by a downward trend, with the percentage of monitored field (%) decreasing from 100% to 80% over the six weeks.

Here is a detailed breakdown of the graph:

1. **X-axis**: The x-axis represents the weeks, with labels starting from W1 and ending at W6.
2. **Y-axis**: The y-axis represents the percentage of monitored field (%) of the crop.
3. **Data Points**: There are four data points plotted on the graph:

Line chart

Figure 2 shows synthetic percentages over six weeks. The healthy-canopy estimate falls from 92% in Week 1 to 84% in Week 4, then rises to 89% in Week 6. The potential-stress estimate follows the opposite pattern, peaking at 16% in Week 4 before declining to 11% in Week 6.

## Example response workflow

1. Detect an unusual spatial or temporal change.
2. Check data quality and confirm that images are comparable.
3. Review recent weather and irrigation records.
4. Send a field scout to inspect the affected zone.
5. Record the observation and update the monitoring history.

## Suggested retrieval questions

- In which week does the healthy-canopy estimate reach its lowest value?
- What is the healthy-canopy estimate in Week 6?
- List the five steps in the example response workflow.

## 5. Data quality, system limitations and glossary

Reliable monitoring depends on data quality. Cloud cover can obscure satellite observations. Sensor drift can make soil readings inaccurate. Missing weather records can distort irrigation recommendations. Differences in image resolution, acquisition date or processing method can also create misleading comparisons.

## Recommended quality checks

- Confirm acquisition date, location and coordinate reference system.
- Identify cloud, shadow and no-data pixels before computing vegetation indicators.
- Calibrate soil sensors and compare readings with field measurements.
- Track missing values and unexpected jumps in sensor time series.
- Keep a record of model version, thresholds and data-processing steps.

## Glossary

| Term                     | Meaning                                                                                 |
|--------------------------|-----------------------------------------------------------------------------------------|
| NDVI                     | Normalized Difference Vegetation Index; an indicator derived from red and near-infrared |
| NIR                      | Near-infrared; a wavelength region strongly reflected by healthy green vegetation.      |
| Remote sensing           | Collecting information about an object or area without direct physical contact.         |
| Volumetric soil moisture | The volume of water in a given volume of soil, often expressed as a percentage.         |
| Reranking                | Reordering retrieved passages according to their relevance to a user query.             |
| Hybrid retrieval         | Combining different search methods, such as keyword and vector search.                  |

Document note: This five-page document is synthetic and designed for software testing and learning. Its sample measurements, figures, and decision rules are illustrative, not real farm data or professional advice.