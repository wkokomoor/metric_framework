# Purpose
This is an enterprise metric management system. The goal is to create well-governed measurements of enterprise performance in a system that can be easily reported on by several teams across the enterprise

Users will define an enterprise metric, such as a Key performance indicator, with information about how it should be calculated and aggregated. 

The Metric definition will run against an analytics database using the metric query defined by the user.

The output of the query will be stored as rows in a separate database. These outputs, which are the values for the metric, can then be easily reported on in enterprise BI tools for executive level consumption.

## Metric Definition
A metric can be one of the following types:
1. Ratio. These types will have a numerator and denominator. Examples includes percentages, rates, ratios, etc. The display value of the calulated metric will also be stored. 
2. Value. These types will store a single value. Examples include counts, dollar values, etc.

A metric definition can be modified. Different versions of the same metric will be stored under the same Metric ID but in a different row in the metric definition table so the changes are tracked over time. Each metric will be associated with a period (day, week, month, quarter, year). 

The metric definition will also have a query string that will be run against the datasource specified. The returned values will be stored as the metric values.

## Metric Values
The values returned from the query string will be stored as a row in the metric values table. 

Metrics of type Ratio need to return a date, numerator, denominator, and display value (calculated). The associated date will be the start date for the period.

Metrics of type Value need to return the display value and associated date.

# Backend
The back end of this system is Python and PostgreSQL which will be run via container.

## Python
Python will read and write configuration from the PostgreSQL database. It will run the Metric definition against the datasource, parse the results, and write the results into the metrics value table.

The Python code will be containerized.

## PostgreSQL
The PostgreSQL database will have the persistant data for the metric framework. This includes the following functions:
1. Configuration of the metric definitions
2. Metric values

### Configuration
Metric definitions will have the following attributes:
- METRIC_ID. Numeric. Unique identifier for a metric definition
- METRIC_SK. String. GUID Surrogate key for a metric definition, which will allow the database to store multiple versions over time.
- METRIC_NAME. String. Display name of the metric definition
- METRIC_DEFINITION. String. Free-text definition of what this is measuring.
- DELETED. Boolean. Indicates if this record has been deleted.
- ACTIVE. Boolean. Indicates if the metric calculations are turned on.
- CURRENT_RECORD. Boolean. Indicates if this is the most current version of the metric.
- METRIC_TYPE. Ratio/Value
- PERIOD. String. Day/Week/Month/Quarter/Year
- DATASOURCE. String. Snowflake/Other.
- CALCULATION. String. Query text to run against the Datasource

### Metric Values
The returned values of metrics will be stored in a table with the following attrobutes:
- METRIC_ID
- METRIC_SK
- DATE
- CALCULATION_TIMESTAMP
- PERIOD
- NUMERATOR
- DENOMINATOR
- DISPLAY_VALUE

# User Interface
The user interface should be lightweight, extremely simple. It should interact with the Python container, which will interact with the database. It will pull the current list of metric definitions (the most current configurations for non-deleted records). There should be a drop down list with the display names. Once selected, the contents of the metric definition will be displayed.

There should be buttons to Edit and Create New. 
- Edit will make the currently selected record editable. If saved, it will save a new version of the metric definition.
- Create new will prompt for a new metric definition creation.

## Additional features
- The User Interface will also be containerized
- When a metric definition is selected, it should retrieve the last 10 values of the metric
- There should be an option to select deleted records