# Large-Scale Fuzzy Matching: LEI Master File vs Database
## Complete Project Documentation

---

## Table of Contents
1. [Project Overview](#project-overview)
2. [Configuration Parameters](#configuration-parameters)
3. [Data Processing Flow](#data-processing-flow)
4. [Function Reference](#function-reference)
5. [Usage Instructions](#usage-instructions)
6. [Performance Considerations](#performance-considerations)
7. [Output Format](#output-format)

---

## Project Overview

### Purpose
This Python script performs **large-scale fuzzy matching** between two datasets:
- **LEI Master File**: Contains ~3.1 million records with company names, Legal Entity Identifiers (LEI), and domicile information
- **Internal Database**: Contains company records with standardized names, company IDs, domicile, and optional LEI values

### Objective
For every record in the database that lacks an LEI assignment, the script:
1. Standardizes company names using consistent normalization rules
2. Performs fuzzy string matching against the entire LEI dataset
3. Identifies the best matching LEI record based on name similarity
4. Exports comprehensive results including both matched and unmatched records

### Key Features
- **Token Set Ratio Algorithm**: Handles company name variations, word order differences, and token variations
- **Multiprocessing Support**: Leverages multiple CPU cores for parallel matching
- **Memory Optimization**: Vectorized preprocessing and efficient array-based lookups
- **Flexible Thresholding**: Always returns best match, with configurable minimum similarity threshold (default 90%)
- **Complete Output Coverage**: Includes matched, below-threshold, and unmatched records
- **Detailed Logging**: Progress tracking and performance statistics

### Technology Stack
- **Pandas**: Data loading and manipulation
- **NumPy**: Vectorized operations and array management
- **RapidFuzz**: High-performance fuzzy string matching with token_set_ratio algorithm
- **Multiprocessing**: Parallel processing for scalability
- **Python 3.7+**: Standard library modules (gc, warnings, Pool, cpu_count)

---

## Configuration Parameters

### File Paths
```python
LEI_FILE_PATH = "lei_master_file.csv"
```
- **Type**: String
- **Description**: Path to the LEI master file containing ~3.1M records
- **Expected Columns**: `name`, `lei`, `domicile`
- **Format**: CSV (comma-separated values)

```python
DB_FILE_PATH = "database_extract.csv"
```
- **Type**: String
- **Description**: Path to the internal database extract
- **Expected Columns**: `standardized_name`, `companyId`, `domicile`, `lei`
- **Format**: CSV

```python
OUTPUT_FILE_PATH = "output_matched_results.csv"
```
- **Type**: String
- **Description**: Path where the output results will be saved
- **Format**: CSV with 8 columns (detailed below)

### Column Specifications

#### LEI Dataset Columns
```python
LEI_COLUMNS = ['name', 'lei', 'domicile']
```
- **name**: Original company name (will be standardized internally)
- **lei**: Legal Entity Identifier (unique identifier)
- **domicile**: Country or jurisdiction code

#### Database Dataset Columns
```python
DB_COLUMNS = ['standardized_name', 'companyId', 'domicile', 'lei']
```
- **standardized_name**: Pre-normalized company name (lowercase, spaces/special chars removed)
- **companyId**: Unique identifier in the internal database
- **domicile**: Country or jurisdiction code
- **lei**: Existing LEI value (NULL/empty for records requiring matching)

### Fuzzy Matching Configuration

```python
FUZZY_ALGORITHM = 'token_set_ratio'
```
- **Type**: String (algorithm identifier)
- **Description**: RapidFuzz algorithm used for similarity scoring
- **Why token_set_ratio**: 
  - Handles word order variations ("Company XYZ Inc" vs "Inc Company XYZ")
  - Tolerates extra or missing tokens
  - Ideal for company name matching
  - Compares sorted token sets for robustness

```python
MIN_SIMILARITY_THRESHOLD = 90
```
- **Type**: Integer (0-100)
- **Description**: Minimum similarity score to classify a match as "MATCHED"
- **Default**: 90%
- **Behavior**: 
  - Scores ≥ 90: Marked as "MATCHED"
  - Scores < 90: Marked as "BELOW_THRESHOLD" (still returned in output)
  - No matches: Marked as "NO_MATCH"

```python
PROCESSOR_SCORER = fuzz.token_set_ratio
```
- **Type**: Function reference
- **Description**: Direct reference to RapidFuzz's token_set_ratio function
- **Purpose**: Used internally for faster execution via direct function call

### Performance Optimization Parameters

```python
CHUNK_SIZE = 50000
```
- **Type**: Integer
- **Description**: Number of database records processed in each chunk
- **Purpose**: Memory management during iteration
- **Note**: Currently defined but not actively used in main loop (can be used for future optimizations)

```python
BATCH_SIZE = 100000
```
- **Type**: Integer
- **Description**: Number of LEI records per process batch
- **Purpose**: Batch processing configuration for multiprocessing
- **Note**: Can be adjusted based on available RAM

```python
USE_MULTIPROCESSING = True
```
- **Type**: Boolean
- **Description**: Enable/disable parallel processing
- **Default**: True (recommended for large datasets)
- **Impact**: 
  - True: Uses multiple CPU cores for faster matching
  - False: Single-threaded execution (slower but simpler)

```python
NUM_PROCESSES = max(1, cpu_count() - 1)
```
- **Type**: Integer
- **Description**: Number of parallel processes to spawn
- **Calculation**: Total CPU cores minus 1 (leaves one core free for system)
- **Example**: 16-core system → 15 processes
- **Range**: Minimum 1 process (always safe)

---

## Data Processing Flow

### Step 1: Data Loading and Preparation
```
Load LEI Dataset → Drop NULL names → Standardize names
Load Database Dataset → Filter records without LEI
```

### Step 2: Name Standardization
For every name in the LEI dataset:
1. Convert to lowercase
2. Remove non-alphanumeric characters (`[^\w]`)
3. Remove all whitespace

**Example:**
```
Original: "Microsoft Corporation Ltd."
Standardized: "microsoftcorporationltd"
```

### Step 3: Fuzzy Matching
For each database record without LEI:
```
Database Record Name → Compare against all 3.1M LEI names
↓
Best Match Found (highest similarity score)
↓
Check if score ≥ MIN_SIMILARITY_THRESHOLD
↓
Return match with score and metadata
```

### Step 4: Output Generation
Compile results into a single DataFrame with:
- Original names from both datasets
- Company ID from database
- LEI from matching record (if found)
- Domiciles from both datasets
- Similarity score
- Match status

### Step 5: Export
Save results to CSV with all records (matched + unmatched)

---

## Function Reference

### Main Functions

#### `load_and_prepare_data()`
**Purpose**: Load both datasets and prepare them for matching

**Input Parameters**: None (uses file paths from configuration)

**Returns**: Tuple of 6 elements
```python
(db_no_lei, lei_df, lei_standardized_names, lei_original_names, lei_lei_values, lei_domiciles)
```

**Key Operations**:
- Loads LEI CSV with specified columns and data types
- Drops records with NULL names from LEI dataset
- Loads database CSV with specified columns
- Filters database to only records without LEI (NULL or empty string)
- Creates standardized names array for LEI records
- Returns both DataFrame and NumPy array versions for efficiency

**Output Variables**:
- `db_no_lei`: DataFrame of database records without LEI
- `lei_df`: Full LEI DataFrame with standardized names
- `lei_standardized_names`: NumPy array of standardized LEI names (for fast lookup)
- `lei_original_names`: NumPy array of original LEI names
- `lei_lei_values`: NumPy array of LEI codes
- `lei_domiciles`: NumPy array of LEI domiciles

---

#### `fuzzy_match_single_record(args)`
**Purpose**: Perform fuzzy matching for one database record against all LEI records

**Input Parameters**:
```python
args = (db_index, db_standardized_name, lei_names, scores_func)
```
- `db_index`: Index/ID of the database record
- `db_standardized_name`: The standardized name to match
- `lei_names`: NumPy array of all standardized LEI names
- `scores_func`: RapidFuzz scorer function (token_set_ratio)

**Returns**: Tuple of 4 elements
```python
(db_index, lei_index, score, matched_name)
```
- `db_index`: Database record index (for result mapping)
- `lei_index`: Index of best matching LEI record (None if no match)
- `score`: Similarity score (0-100)
- `matched_name`: The matched LEI name (None if no match)

**Algorithm**:
1. Uses `process.extractOne()` from RapidFuzz
2. Finds the single best match without scoring all candidates
3. Returns match if score ≥ MIN_SIMILARITY_THRESHOLD
4. Returns best match even if below threshold (for visibility)
5. Returns None for lei_index only if no match exists at all

**Why extractOne()?**
- Optimized for finding top-1 matches
- Much faster than scoring all candidates
- Ideal for this use case where only best match is needed

---

#### `batch_fuzzy_match(db_records, lei_standardized_names)`
**Purpose**: Orchestrate fuzzy matching with multiprocessing support

**Input Parameters**:
- `db_records`: NumPy array of database standardized names to match
- `lei_standardized_names`: NumPy array of all LEI standardized names

**Returns**: Dictionary
```python
{db_index: (lei_index, score, matched_name), ...}
```

**Processing Options**:
- **Multiprocessing Path** (if `USE_MULTIPROCESSING=True` and `NUM_PROCESSES > 1`):
  - Creates a process pool with NUM_PROCESSES workers
  - Uses `pool.imap_unordered()` for efficient parallel processing
  - Chunk size of 1000 for balanced work distribution
  - Progress printed every 10,000 records

- **Single-Threaded Path** (fallback):
  - Processes records sequentially
  - Useful for debugging or small datasets
  - Progress printed every 10,000 records

**Key Features**:
- Constructs `match_args` list with all parameters for each record
- Stores results in dictionary indexed by database record index
- Progress tracking for long-running operations
- Graceful fallback if multiprocessing unavailable

---

#### `generate_output(db_no_lei, lei_df, match_results, lei_standardized_names, lei_original_names, lei_lei_values, lei_domiciles)`
**Purpose**: Construct the final output DataFrame with all matched and unmatched records

**Input Parameters**:
- `db_no_lei`: DataFrame of database records without LEI
- `lei_df`: Full LEI DataFrame (unused in current implementation, available for future use)
- `match_results`: Dictionary from `batch_fuzzy_match()`
- `lei_standardized_names`: NumPy array of standardized LEI names
- `lei_original_names`: NumPy array of original LEI names
- `lei_lei_values`: NumPy array of LEI codes
- `lei_domiciles`: NumPy array of LEI domiciles

**Returns**: DataFrame with 8 columns
```python
[
  'lei_original_name',      # Company name from LEI dataset
  'database_original_name', # Company name from database
  'companyId',              # Database company identifier
  'lei',                    # Legal Entity Identifier (if matched)
  'lei_domicile',           # Domicile from LEI dataset
  'database_domicile',      # Domicile from database
  'similarity_score',       # Similarity score (0-100)
  'match_status'            # 'MATCHED', 'BELOW_THRESHOLD', 'NO_MATCH', 'ERROR'
]
```

**Processing Logic**:
1. Iterates through each database record without LEI
2. For each record, checks match_results dictionary
3. If match found:
   - Score ≥ 90: Status = "MATCHED"
   - Score < 90: Status = "BELOW_THRESHOLD"
4. If no match found: Status = "NO_MATCH", LEI-related fields = NULL
5. Handles edge cases (missing results, errors)

**Statistics Output**:
- Prints count of MATCHED records
- Prints count of BELOW_THRESHOLD records
- Prints count of NO_MATCH records

---

#### `main()`
**Purpose**: Orchestrate the complete fuzzy matching workflow

**Execution Flow**:
```
1. Print header/initialization message
2. Call load_and_prepare_data()
3. IF database records exist:
   a. Call batch_fuzzy_match()
   b. Call generate_output()
   c. Export to CSV
   d. Print success message
4. ELSE:
   a. Print warning (no records to process)
5. Print footer/completion message
```

**No Parameters or Return Values**

**Key Responsibilities**:
- Coordinates all major functions
- Error handling and validation
- User-facing logging messages
- File export management
- Exit status messaging

---

## Usage Instructions

### Prerequisites
Install required packages:
```bash
pip install pandas numpy rapidfuzz
```

### Configuration Steps
1. Open the script and locate the **CONFIGURATION SECTION**
2. Update file paths:
   ```python
   LEI_FILE_PATH = "/path/to/your/lei_master_file.csv"
   DB_FILE_PATH = "/path/to/your/database_extract.csv"
   OUTPUT_FILE_PATH = "/path/to/output/output_matched_results.csv"
   ```

3. Adjust parameters if needed:
   ```python
   MIN_SIMILARITY_THRESHOLD = 90  # Change threshold as needed
   USE_MULTIPROCESSING = True     # Disable if testing/debugging
   ```

### Execution
```bash
python fuzzy_matching_script.py
```

### Expected Output (Console)
```
================================================================================
LARGE-SCALE FUZZY MATCHING: LEI MASTER FILE vs DATABASE
================================================================================
[INFO] Loading LEI master file...
[INFO] LEI dataset loaded: 3,100,000 records
[INFO] Loading database extract...
[INFO] Database dataset loaded: 50,000 records
[INFO] Records without LEI to match: 25,000
[INFO] Initiating fuzzy matching process...
[INFO] Using multiprocessing with 15 processes...
[PROGRESS] Processed 10,000 records...
[PROGRESS] Processed 20,000 records...
[INFO] Fuzzy matching completed for 25,000 records
[INFO] Generating output dataframe...
[INFO] Output dataframe created: 25,000 records
[STATS] Matched (>=90%): 22,500
[STATS] Below threshold: 2,000
[STATS] No match found: 500
[INFO] Exporting results to /path/to/output/output_matched_results.csv...
[SUCCESS] Output file saved: /path/to/output/output_matched_results.csv
[INFO] Total rows exported: 25,000
================================================================================
FUZZY MATCHING PROCESS COMPLETED
================================================================================
```

---

## Performance Considerations

### Time Complexity
- **Per-Record Matching**: O(n log n) where n = number of LEI records (~3.1M)
- **Total Complexity**: O(m × n log n) where m = database records without LEI
- **With Multiprocessing**: Approximately O((m × n log n) / p) where p = number of processes

### Memory Usage
- **LEI Dataset**: ~500 MB (3.1M records × ~160 bytes/record)
- **Database Dataset**: ~50-100 MB (typically smaller than LEI)
- **Working Memory**: ~1-2 GB for arrays, temporary data structures
- **Total Estimated**: 2-3 GB for 3.1M LEI records + 50K database records
- **Minimum Recommended RAM**: 16 GB (for safe operation)
- **Recommended RAM**: 32-64 GB (for optimal performance)

### Optimization Techniques Implemented

#### 1. Vectorized Preprocessing
```python
lei_df['standardized_lei_name'] = (
    lei_df['name']
    .str.lower()
    .str.replace(r'[^\w]', '', regex=True)
    .str.replace(r'\s+', '', regex=True)
)
```
- Uses Pandas vectorized string operations
- Much faster than row-by-row processing

#### 2. NumPy Array Conversion
```python
lei_standardized_names = lei_df['standardized_lei_name'].values
```
- Converts to NumPy arrays for faster access
- ~10x faster than DataFrame column access in loops

#### 3. Multiprocessing with Pool
```python
with Pool(NUM_PROCESSES) as pool:
    for result in pool.imap_unordered(...):
```
- Distributes workload across CPU cores
- `imap_unordered` provides results as soon as available (no sorting)
- Leaves one core free for system processes

#### 4. RapidFuzz extractOne() Optimization
```python
best_match = process.extractOne(query, choices, scorer=scorer_func)
```
- Only finds the top-1 match (no unnecessary scoring)
- Highly optimized C implementation
- ~100x faster than naive string comparison loops

#### 5. Chunksize Configuration
```python
pool.imap_unordered(func, args, chunksize=1000)
```
- Balances memory usage and process scheduling overhead
- Default 1000 provides good performance for large datasets

### Performance Tuning Recommendations

| Scenario | Recommendation |
|----------|-----------------|
| **Slow Performance** | Increase `NUM_PROCESSES` if CPU usage < 80% |
| **Memory Issues** | Reduce `BATCH_SIZE` or process in smaller chunks |
| **For Testing** | Set `USE_MULTIPROCESSING = False` for simpler debugging |
| **Large LEI Dataset** | Pre-filter LEI records by domicile to reduce comparison set |
| **Time Constraints** | Implement early termination or sampling strategies |

---

## Output Format

### CSV Output Structure
The output file contains one row per database record without LEI, with 8 columns:

| Column Name | Data Type | Description | Example |
|------------|-----------|-------------|---------|
| `lei_original_name` | String or NULL | Company name from LEI dataset | "Microsoft Corporation" |
| `database_original_name` | String | Standardized name from database | "microsoftcorporation" |
| `companyId` | String | Internal database company ID | "DB12345" |
| `lei` | String or NULL | Legal Entity Identifier | "5493001KJTIIGC8Y1R12" |
| `lei_domicile` | String or NULL | Country/jurisdiction (LEI) | "US" |
| `database_domicile` | String | Country/jurisdiction (Database) | "US" |
| `similarity_score` | Float or NULL | Fuzzy match similarity (0-100) | 95.5 |
| `match_status` | String | Status of the match | "MATCHED" |

### Match Status Values
- **MATCHED**: Similarity score ≥ 90%, high-confidence match
- **BELOW_THRESHOLD**: Similarity score < 90%, possible match (manual review recommended)
- **NO_MATCH**: No match found in entire LEI dataset
- **ERROR**: Unexpected error during processing (rare)

### Sample Output
```csv
lei_original_name,database_original_name,companyId,lei,lei_domicile,database_domicile,similarity_score,match_status
Microsoft Corp,microsoftcorp,C001,5493001KJTIIGC8Y1R12,US,US,100.0,MATCHED
Apple Inc,appleinc,C002,254900OPOU0VYOVTR493,US,US,98.5,MATCHED
Google LLC,googlellc,C003,,GB,US,,NO_MATCH
Amazon Com Inc,amazoncomincorporated,C004,5493001SV0DUO60OU985,US,US,85.2,BELOW_THRESHOLD
```

### Post-Processing Recommendations
1. **Filter by Status**: Focus on MATCHED records first; review BELOW_THRESHOLD manually
2. **Domicile Comparison**: Investigate where `lei_domicile ≠ database_domicile`
3. **Score Analysis**: Analyze score distribution to understand match quality
4. **Manual Review**: High-priority review for BELOW_THRESHOLD and NO_MATCH with high importance

---

## Limitations and Considerations

### Known Limitations
1. **Name-Only Matching**: Relies solely on company name; doesn't use other identifiers
2. **Domicile Unused**: Domicile information not used in matching algorithm
3. **Typos in LEI Database**: May miss matches if LEI dataset contains significant misspellings
4. **Language Dependency**: Optimized for English company names; multilingual support limited
5. **Special Cases**: Holding companies, subsidiaries, and aliases may not match

### Future Enhancement Opportunities
1. Implement domicile-aware pre-filtering to reduce matching set
2. Use n-gram analysis for better handling of abbreviations
3. Incorporate company registration numbers as secondary matching
4. Add machine learning model for confidence scoring
5. Implement progressive matching strategy (exact → fuzzy)

---

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'rapidfuzz'"
**Solution**: Install RapidFuzz: `pip install rapidfuzz`

### Issue: Out of Memory Error
**Solution**: 
- Increase available system RAM
- Process database in smaller batches
- Filter LEI dataset by domicile first

### Issue: Script Running Very Slowly
**Solution**:
- Check CPU usage; if < 80%, increase NUM_PROCESSES
- Verify file I/O speed (use SSD for data files)
- Consider pre-filtering large datasets

### Issue: All Matches Have Low Scores
**Solution**:
- Verify name standardization is consistent between datasets
- Check for encoding issues in source files
- Manually inspect sample records for data quality

---

## Example Workflow

```python
# 1. Prepare your CSV files with correct columns
# LEI File: name, lei, domicile
# DB File: standardized_name, companyId, domicile, lei

# 2. Update configuration in script
LEI_FILE_PATH = "lei_data.csv"
DB_FILE_PATH = "my_database.csv"
OUTPUT_FILE_PATH = "results.csv"

# 3. Run the script
python fuzzy_matching_script.py

# 4. Review results
# - Check output_matched_results.csv
# - Filter for match_status == 'MATCHED' for high-confidence results
# - Manually review BELOW_THRESHOLD records
# - Investigate NO_MATCH records for data quality issues
```

---

**Last Updated**: November 30, 2025  
**Version**: 1.0  
**Author**: Data Engineering Team  
**Language**: Python 3.7+