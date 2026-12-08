"""
Generate Pentaho Data Integration (PDI) 9.4 Transformations (.ktr) for Anggota 2 (Soal 2)
following a clean Medallion Architecture (Raw -> Bronze -> Silver):

1. pentaho/01_extract_integrate.ktr      [Raw -> Bronze, 8 steps, Soal 2.1]
   - Extract CSV (${INPUT_CSV}, 50 cols) + 3x JSON lookup files
   - Integrate via 3x Stream Lookup -> adds 3 *_desc columns (53 cols total)
   - Write Bronze checkpoint: pentaho/staging/${BRONZE_FILE}.csv

2. pentaho/02_validate_clean_split.ktr   [Bronze -> Silver, 12 steps, Soal 2.2 & 2.3]
   - Read Bronze checkpoint: pentaho/staging/${BRONZE_FILE}.csv (53 cols)
   - Validate via Data Validator + Error Handling -> Add Error Timestamp -> pentaho/logs/${ERROR_LOG_FILE}.csv
   - Filter Rows (drop gender='Unknown/Invalid' and Expired discharge IDs 11,19,20,21) -> pentaho/logs/filtered_out_rows.csv
   - Handle Missing Values (? -> Unknown, None -> Not Tested)
   - Drop unused columns (weight, examide, citoglipton) & cast 13 numeric cols to Integer (Copy mode)
   - Write Silver checkpoints ready for Anggota 3 (Output/Load to MySQL & MongoDB):
       * pentaho/staging/${STG_MYSQL_FILE}.csv   (25 cols -> 03_load_mysql.ktr)
       * pentaho/staging/${STG_MONGO_FILE}.csv   (30 cols -> 04_load_mongodb.ktr)
"""

from pathlib import Path
from xml.sax.saxutils import escape


CSV_COLUMNS = [
    "encounter_id", "patient_nbr", "race", "gender", "age", "weight",
    "admission_type_id", "discharge_disposition_id", "admission_source_id",
    "time_in_hospital", "payer_code", "medical_specialty",
    "num_lab_procedures", "num_procedures", "num_medications",
    "number_outpatient", "number_emergency", "number_inpatient",
    "diag_1", "diag_2", "diag_3", "number_diagnoses",
    "max_glu_serum", "A1Cresult",
    "metformin", "repaglinide", "nateglinide", "chlorpropamide", "glimepiride",
    "acetohexamide", "glipizide", "glyburide", "tolbutamide", "pioglitazone",
    "rosiglitazone", "acarbose", "miglitol", "troglitazone", "tolazamide",
    "examide", "citoglipton", "insulin",
    "glyburide-metformin", "glipizide-metformin", "glimepiride-pioglitazone",
    "metformin-rosiglitazone", "metformin-pioglitazone",
    "change", "diabetesMed", "readmitted",
]

BRONZE_COLUMNS = CSV_COLUMNS + [
    "admission_type_desc",
    "discharge_disposition_desc",
    "admission_source_desc",
]

INT_COLUMNS = [
    "encounter_id", "patient_nbr",
    "admission_type_id", "discharge_disposition_id", "admission_source_id",
    "time_in_hospital", "num_lab_procedures", "num_procedures",
    "num_medications", "number_outpatient", "number_emergency",
    "number_inpatient", "number_diagnoses",
]

MYSQL_COLUMNS = [
    "encounter_id", "patient_nbr", "race", "gender", "age",
    "admission_type_id", "admission_type_desc",
    "discharge_disposition_id", "discharge_disposition_desc",
    "admission_source_id", "admission_source_desc",
    "time_in_hospital", "payer_code", "medical_specialty",
    "num_lab_procedures", "num_procedures", "num_medications",
    "number_outpatient", "number_emergency", "number_inpatient",
    "diag_1", "diag_2", "diag_3", "number_diagnoses", "readmitted",
]

MONGO_COLUMNS = [
    "encounter_id", "patient_nbr", "age", "gender",
    "max_glu_serum", "A1Cresult", "change", "diabetesMed", "readmitted",
    "metformin", "repaglinide", "nateglinide", "chlorpropamide", "glimepiride",
    "acetohexamide", "glipizide", "glyburide", "tolbutamide", "pioglitazone",
    "rosiglitazone", "acarbose", "miglitol", "troglitazone", "tolazamide",
    "insulin", "glyburide-metformin", "glipizide-metformin",
    "glimepiride-pioglitazone", "metformin-rosiglitazone", "metformin-pioglitazone",
]


def xml_csv_input_fields(columns: list[str]) -> str:
    blocks = []
    for col in columns:
        blocks.append(f"""      <field>
        <name>{escape(col)}</name>
        <type>String</type>
        <format/>
        <currency/>
        <decimal/>
        <group/>
        <length>-1</length>
        <precision>-1</precision>
        <trim_type>both</trim_type>
      </field>""")
    return "\n".join(blocks)


def xml_json_input(step_name: str, json_filename: str, id_alias: str, desc_alias: str, x: int, y: int) -> str:
    return f"""  <step>
    <name>{escape(step_name)}</name>
    <type>JsonInput</type>
    <description>Extract referensi JSON {escape(json_filename)}</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <include>N</include>
    <include_field/>
    <rownum>N</rownum>
    <addresultfile>N</addresultfile>
    <readurl>N</readurl>
    <removeSourceField>N</removeSourceField>
    <IsIgnoreEmptyFile>N</IsIgnoreEmptyFile>
    <doNotFailIfNoFile>N</doNotFailIfNoFile>
    <ignoreMissingPath>N</ignoreMissingPath>
    <defaultPathLeafToNull>Y</defaultPathLeafToNull>
    <rownum_field/>
    <file>
      <name>${{Internal.Transformation.Filename.Directory}}/../dataset/{escape(json_filename)}</name>
      <filemask/>
      <exclude_filemask/>
      <file_required>Y</file_required>
      <include_subfolders>N</include_subfolders>
    </file>
    <fields>
      <field>
        <name>{escape(id_alias)}</name>
        <path>$[*].id</path>
        <type>String</type>
        <format/>
        <currency/>
        <decimal/>
        <group/>
        <length>-1</length>
        <precision>-1</precision>
        <trim_type>both</trim_type>
        <repeat>N</repeat>
      </field>
      <field>
        <name>{escape(desc_alias)}</name>
        <path>$[*].description</path>
        <type>String</type>
        <format/>
        <currency/>
        <decimal/>
        <group/>
        <length>-1</length>
        <precision>-1</precision>
        <trim_type>both</trim_type>
        <repeat>N</repeat>
      </field>
    </fields>
    <limit>0</limit>
    <IsInFields>N</IsInFields>
    <IsAFile>N</IsAFile>
    <valueField/>
    <shortFileFieldName/>
    <pathFieldName/>
    <hiddenFieldName/>
    <lastModificationTimeFieldName/>
    <uriNameFieldName/>
    <rootUriNameFieldName/>
    <extensionFieldName/>
    <sizeFieldName/>
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>{x}</xloc><yloc>{y}</yloc><draw>Y</draw></GUI>
  </step>"""


def xml_stream_lookup(step_name: str, lookup_step: str, main_key: str, lookup_key: str, lookup_val: str, out_col: str, x: int, y: int) -> str:
    return f"""  <step>
    <name>{escape(step_name)}</name>
    <type>StreamLookup</type>
    <description>Integrasi {escape(main_key)} dengan deskripsi JSON</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <from>{escape(lookup_step)}</from>
    <input_sorted>N</input_sorted>
    <preserve_memory>Y</preserve_memory>
    <sorted_list>N</sorted_list>
    <integer_pair>N</integer_pair>
    <lookup>
      <key>
        <name>{escape(main_key)}</name>
        <field>{escape(lookup_key)}</field>
      </key>
      <value>
        <name>{escape(lookup_val)}</name>
        <rename>{escape(out_col)}</rename>
        <default>Unknown</default>
        <type>String</type>
      </value>
    </lookup>
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>{x}</xloc><yloc>{y}</yloc><draw>Y</draw></GUI>
  </step>"""


def xml_validator_rule(
    field_name: str,
    val_name: str,
    err_code: str,
    err_desc: str,
    regex: str = "",
    allowed: list[str] | None = None,
) -> str:
    if allowed:
        vals = "\n".join(f"        <value>{escape(v)}</value>" for v in allowed)
        allowed_xml = f"<allowed_value>\n{vals}\n      </allowed_value>"
    else:
        allowed_xml = "<allowed_value/>"

    regex_xml = f"<regular_expression>{escape(regex)}</regular_expression>" if regex else "<regular_expression/>"

    return f"""      <validator_field>
        <name>{escape(field_name)}</name>
        <validation_name>{escape(val_name)}</validation_name>
        <max_length/>
        <min_length/>
        <null_allowed>N</null_allowed>
        <only_null_allowed>N</only_null_allowed>
        <only_numeric_allowed>N</only_numeric_allowed>
        <data_type>String</data_type>
        <data_type_verified>N</data_type_verified>
        <conversion_mask/>
        <decimal_symbol/>
        <grouping_symbol/>
        <max_value/>
        <min_value/>
        <start_string/>
        <end_string/>
        <start_string_not_allowed/>
        <end_string_not_allowed/>
        {regex_xml}
        <regular_expression_not_allowed/>
        <error_code>{escape(err_code)}</error_code>
        <error_description>{escape(err_desc)}</error_description>
        <is_sourcing_values>N</is_sourcing_values>
        <sourcing_step/>
        <sourcing_field/>
        {allowed_xml}
      </validator_field>"""


def xml_replace_fields() -> str:
    rules = [
        ("race", r"^\?$", "Unknown"),
        ("payer_code", r"^\?$", "Unknown"),
        ("medical_specialty", r"^\?$", "Unknown"),
        ("diag_1", r"^\?$", "Unknown"),
        ("diag_2", r"^\?$", "Unknown"),
        ("diag_3", r"^\?$", "Unknown"),
        ("max_glu_serum", r"^None$", "Not Tested"),
        ("A1Cresult", r"^None$", "Not Tested"),
    ]
    blocks = []
    for col, src, dst in rules:
        blocks.append(f"""      <field>
        <in_stream_name>{escape(col)}</in_stream_name>
        <out_stream_name/>
        <use_regex>yes</use_regex>
        <replace_string>{escape(src)}</replace_string>
        <replace_by_string>{escape(dst)}</replace_by_string>
        <set_empty_string>N</set_empty_string>
        <replace_field_by_string/>
        <whole_word>no</whole_word>
        <case_sensitive>no</case_sensitive>
        <is_unicode>no</is_unicode>
      </field>""")
    return "\n".join(blocks)


def xml_int_meta_casts() -> str:
    blocks = []
    for col in INT_COLUMNS:
        blocks.append(f"""      <meta>
        <name>{escape(col)}</name>
        <rename>{escape(col)}</rename>
        <type>Integer</type>
        <length>-2</length>
        <precision>0</precision>
        <conversion_mask>#</conversion_mask>
        <date_format_lenient>false</date_format_lenient>
        <date_format_locale/>
        <date_format_timezone/>
        <lenient_string_to_number>false</lenient_string_to_number>
        <encoding/>
        <decimal_symbol/>
        <grouping_symbol/>
        <currency_symbol/>
        <storage_type/>
      </meta>""")
    return "\n".join(blocks)


def xml_select_fields(columns: list[str]) -> str:
    return "\n".join(f"      <field>\n        <name>{escape(c)}</name>\n      </field>" for c in columns)


def xml_text_output_fields(columns: list[str], int_set: set[str] | None = None) -> str:
    int_set = int_set or set()
    blocks = []
    for col in columns:
        ftype = "Integer" if col in int_set else "String"
        fmt = "#" if ftype == "Integer" else ""
        blocks.append(f"""      <field>
        <name>{escape(col)}</name>
        <type>{ftype}</type>
        <format>{fmt}</format>
        <currency/>
        <decimal/>
        <group/>
        <nullif/>
        <trim_type>none</trim_type>
        <length>-1</length>
        <precision>-1</precision>
      </field>""")
    return "\n".join(blocks)


def build_01_extract_integrate() -> str:
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<transformation>
  <info>
    <name>01_extract_integrate</name>
    <description>Stage 1 (Raw -&gt; Bronze): Ekstraksi 2 format berbeda (CSV + 3 JSON) dan Integrasi via Stream Lookup (Soal 2.1)</description>
    <extended_description>Membaca diabetic_data.csv (50 kolom) dan 3 file referensi JSON (admission_types, discharge_dispositions, admission_sources), menggabungkannya dengan Stream Lookup, lalu menyimpannya ke checkpoint Bronze pentaho/staging/bronze_integrated.csv (53 kolom).</extended_description>
    <trans_version>2.1</trans_version>
    <trans_type>Normal</trans_type>
    <trans_status>0</trans_status>
    <directory>/</directory>
    <parameters>
      <parameter>
        <name>INPUT_CSV</name>
        <default_value>diabetic_data.csv</default_value>
        <description>Nama file CSV di folder dataset/ (ganti ke diabetic_data_with_errors.csv untuk simulasi Error Handling)</description>
      </parameter>
      <parameter>
        <name>BRONZE_FILE</name>
        <default_value>bronze_integrated</default_value>
        <description>Nama dasar file Bronze CSV di pentaho/staging/</description>
      </parameter>
    </parameters>
    <log>
      <trans-log-table><connection/><schema/><table/><size_limit_lines/><interval/><timeout_days/></trans-log-table>
      <perf-log-table><connection/><schema/><table/><interval/><timeout_days/></perf-log-table>
      <channel-log-table><connection/><schema/><table/><timeout_days/></channel-log-table>
      <step-log-table><connection/><schema/><table/><timeout_days/></step-log-table>
      <metrics-log-table><connection/><schema/><table/><timeout_days/></metrics-log-table>
    </log>
    <maxdate><connection/><table/><field/><offset>0.0</offset><maxdiff>0.0</maxdiff></maxdate>
    <size_rowset>10000</size_rowset>
    <sleep_time_empty>50</sleep_time_empty>
    <sleep_time_full>50</sleep_time_full>
    <unique_connections>N</unique_connections>
    <feedback_shown>Y</feedback_shown>
    <feedback_size>50000</feedback_size>
    <using_thread_priorities>Y</using_thread_priorities>
    <shared_objects_file/>
    <capture_step_performance>N</capture_step_performance>
    <step_performance_capturing_delay>1000</step_performance_capturing_delay>
    <step_performance_capturing_size_limit>100</step_performance_capturing_size_limit>
    <dependencies/>
    <partitionschemas/>
    <slaveservers/>
    <clusterschemas/>
    <created_user>Anggota 2</created_user>
    <created_date>2026/12/08 21:40:00.000</created_date>
    <modified_user>Anggota 2</modified_user>
    <modified_date>2026/12/08 21:40:00.000</modified_date>
    <key_for_session_key>H4sIAAAAAAAAAAMAAAAAAAAAAAA=</key_for_session_key>
    <is_key_private>N</is_key_private>
  </info>
  <notepads>
    <notepad>
      <note>STAGE 1 (RAW -&gt; BRONZE) — EKSTRAKSI &amp; INTEGRASI (SOAL 2.1)
- Sumber 1 (CSV): dataset/${{INPUT_CSV}} (50 kolom)
- Sumber 2 (JSON): admission_types.json, discharge_dispositions.json, admission_sources.json
- Integrasi: 3x Stream Lookup -&gt; menghasilkan checkpoint pentaho/staging/${{BRONZE_FILE}}.csv (53 kolom)</note>
      <xloc>64</xloc>
      <yloc>32</yloc>
      <width>680</width>
      <heigth>76</heigth>
      <fontname>Segoe UI</fontname>
      <fontsize>9</fontsize>
      <fontbold>N</fontbold>
      <fontitalic>N</fontitalic>
      <fontcolorred>0</fontcolorred>
      <fontcolorgreen>0</fontcolorgreen>
      <fontcolorblue>0</fontcolorblue>
      <backgroundcolorred>255</backgroundcolorred>
      <backgroundcolorgreen>242</backgroundcolorgreen>
      <backgroundcolorblue>204</backgroundcolorblue>
      <bordercolorred>180</bordercolorred>
      <bordercolorgreen>140</bordercolorgreen>
      <bordercolorblue>60</bordercolorblue>
      <drawshadow>Y</drawshadow>
    </notepad>
  </notepads>
  <order>
    <hop><from>Extract CSV - Diabetic Data</from><to>Lookup Admission Type</to><enabled>Y</enabled></hop>
    <hop><from>Extract JSON - Admission Types</from><to>Lookup Admission Type</to><enabled>Y</enabled></hop>
    <hop><from>Lookup Admission Type</from><to>Lookup Discharge Disposition</to><enabled>Y</enabled></hop>
    <hop><from>Extract JSON - Discharge Dispositions</from><to>Lookup Discharge Disposition</to><enabled>Y</enabled></hop>
    <hop><from>Lookup Discharge Disposition</from><to>Lookup Admission Source</to><enabled>Y</enabled></hop>
    <hop><from>Extract JSON - Admission Sources</from><to>Lookup Admission Source</to><enabled>Y</enabled></hop>
    <hop><from>Lookup Admission Source</from><to>Output Bronze - Integrated CSV</to><enabled>Y</enabled></hop>
  </order>

  <step>
    <name>Extract CSV - Diabetic Data</name>
    <type>CsvInput</type>
    <description>Membaca data kunjungan pasien diabetes dari file CSV mentah</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <filename>${{Internal.Transformation.Filename.Directory}}/../dataset/${{INPUT_CSV}}</filename>
    <filename_field/>
    <rownum_field/>
    <include_filename>N</include_filename>
    <separator>,</separator>
    <enclosure>"</enclosure>
    <header>Y</header>
    <buffer_size>50000</buffer_size>
    <lazy_conversion>N</lazy_conversion>
    <add_filename_result>N</add_filename_result>
    <parallel>N</parallel>
    <newline_possible>N</newline_possible>
    <format>mixed</format>
    <encoding>UTF-8</encoding>
    <fields>
{xml_csv_input_fields(CSV_COLUMNS)}
    </fields>
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>96</xloc><yloc>288</yloc><draw>Y</draw></GUI>
  </step>

{xml_json_input("Extract JSON - Admission Types", "admission_types.json", "ref_adm_id", "ref_adm_desc", 288, 160)}

{xml_json_input("Extract JSON - Discharge Dispositions", "discharge_dispositions.json", "ref_dis_id", "ref_dis_desc", 480, 160)}

{xml_json_input("Extract JSON - Admission Sources", "admission_sources.json", "ref_src_id", "ref_src_desc", 672, 160)}

{xml_stream_lookup("Lookup Admission Type", "Extract JSON - Admission Types", "admission_type_id", "ref_adm_id", "ref_adm_desc", "admission_type_desc", 288, 288)}

{xml_stream_lookup("Lookup Discharge Disposition", "Extract JSON - Discharge Dispositions", "discharge_disposition_id", "ref_dis_id", "ref_dis_desc", "discharge_disposition_desc", 480, 288)}

{xml_stream_lookup("Lookup Admission Source", "Extract JSON - Admission Sources", "admission_source_id", "ref_src_id", "ref_src_desc", "admission_source_desc", 672, 288)}

  <step>
    <name>Output Bronze - Integrated CSV</name>
    <type>TextFileOutput</type>
    <description>Checkpoint Bronze 53 kolom (50 kolom CSV + 3 kolom deskripsi JSON)</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <separator>,</separator>
    <enclosure>"</enclosure>
    <enclosure_forced>N</enclosure_forced>
    <enclosure_fix_disabled>N</enclosure_fix_disabled>
    <header>Y</header>
    <footer>N</footer>
    <format>DOS</format>
    <compression>None</compression>
    <encoding>UTF-8</encoding>
    <endedLine/>
    <fileNameInField>N</fileNameInField>
    <fileNameField/>
    <create_parent_folder>Y</create_parent_folder>
    <file>
      <name>${{Internal.Transformation.Filename.Directory}}/staging/${{BRONZE_FILE}}</name>
      <servlet_output>N</servlet_output>
      <do_not_open_new_file_init>N</do_not_open_new_file_init>
      <extention>csv</extention>
      <append>N</append>
      <split>N</split>
      <haspartno>N</haspartno>
      <add_date>N</add_date>
      <add_time>N</add_time>
      <SpecifyFormat>N</SpecifyFormat>
      <date_time_format/>
      <add_to_result_filenames>Y</add_to_result_filenames>
      <pad>N</pad>
      <fast_dump>N</fast_dump>
      <splitevery/>
    </file>
    <fields>
{xml_text_output_fields(BRONZE_COLUMNS)}
    </fields>
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>864</xloc><yloc>288</yloc><draw>Y</draw></GUI>
  </step>

  <step_error_handling/>
  <slave-step-copy-partition-distribution/>
  <slave_transformation>N</slave_transformation>
  <attributes/>
</transformation>
"""


def build_02_validate_clean_split() -> str:
    validator_rules = "\n".join([
        xml_validator_rule(
            "encounter_id", "Valid encounter_id", "ERR_ENC_ID",
            "encounter_id wajib bilangan bulat positif", regex=r"^[1-9][0-9]*$"
        ),
        xml_validator_rule(
            "patient_nbr", "Valid patient_nbr", "ERR_PAT_NBR",
            "patient_nbr wajib bilangan bulat positif", regex=r"^[1-9][0-9]*$"
        ),
        xml_validator_rule(
            "time_in_hospital", "Valid time_in_hospital (1-14)", "ERR_TIME_HOSP",
            "time_in_hospital harus angka bulat antara 1 sampai 14 hari", regex=r"^([1-9]|1[0-4])$"
        ),
        xml_validator_rule(
            "num_lab_procedures", "Valid num_lab_procedures", "ERR_LAB_PROC",
            "num_lab_procedures harus bilangan bulat >= 0", regex=r"^[0-9]+$"
        ),
        xml_validator_rule(
            "num_procedures", "Valid num_procedures", "ERR_NUM_PROC",
            "num_procedures harus bilangan bulat >= 0", regex=r"^[0-9]+$"
        ),
        xml_validator_rule(
            "num_medications", "Valid num_medications", "ERR_NUM_MED",
            "num_medications harus bilangan bulat >= 0", regex=r"^[0-9]+$"
        ),
        xml_validator_rule(
            "readmitted", "Valid readmitted status", "ERR_READMITTED",
            "readmitted harus salah satu dari NO, >30, atau <30", allowed=["NO", ">30", "<30"]
        ),
    ])

    error_log_cols = [
        "error_timestamp", "encounter_id", "patient_nbr",
        "time_in_hospital", "num_lab_procedures", "num_medications", "readmitted",
        "error_count", "error_fields", "error_codes", "error_descriptions",
    ]
    error_log_fields_xml = xml_text_output_fields(error_log_cols, {"error_count"}).replace(
        "<name>error_timestamp</name>\n        <type>String</type>\n        <format></format>",
        "<name>error_timestamp</name>\n        <type>Date</type>\n        <format>yyyy-MM-dd HH:mm:ss</format>",
    )

    filtered_out_cols = [
        "encounter_id", "patient_nbr", "gender",
        "discharge_disposition_id", "discharge_disposition_desc", "readmitted",
    ]

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<transformation>
  <info>
    <name>02_validate_clean_split</name>
    <description>Stage 2 (Bronze -&gt; Silver): Validasi + Error Handling, Filtering, Handling Missing Values, dan Split Staging MySQL/MongoDB (Soal 2.2 &amp; 2.3)</description>
    <extended_description>Membaca checkpoint Bronze pentaho/staging/${{BRONZE_FILE}}.csv, menerapkan Data Validator + Error Handling ke file log, memfilter gender invalid &amp; pasien meninggal, menangani missing values (? -&gt; Unknown, None -&gt; Not Tested), menghapus kolom tidak terpakai, lalu menghasilkan 2 file Silver staging bersih siap muat oleh Anggota 3 ke MySQL &amp; MongoDB.</extended_description>
    <trans_version>2.1</trans_version>
    <trans_type>Normal</trans_type>
    <trans_status>0</trans_status>
    <directory>/</directory>
    <parameters>
      <parameter>
        <name>BRONZE_FILE</name>
        <default_value>bronze_integrated</default_value>
        <description>Nama dasar file Bronze CSV di pentaho/staging/ hasil Stage 1</description>
      </parameter>
      <parameter>
        <name>ERROR_LOG_FILE</name>
        <default_value>etl_error_rows</default_value>
        <description>Nama dasar file error log CSV di pentaho/logs/</description>
      </parameter>
      <parameter>
        <name>STG_MYSQL_FILE</name>
        <default_value>stg_encounters_mysql</default_value>
        <description>Nama dasar file Silver staging MySQL (25 kolom) di pentaho/staging/</description>
      </parameter>
      <parameter>
        <name>STG_MONGO_FILE</name>
        <default_value>stg_medications_mongodb</default_value>
        <description>Nama dasar file Silver staging MongoDB (30 kolom) di pentaho/staging/</description>
      </parameter>
    </parameters>
    <log>
      <trans-log-table><connection/><schema/><table/><size_limit_lines/><interval/><timeout_days/></trans-log-table>
      <perf-log-table><connection/><schema/><table/><interval/><timeout_days/></perf-log-table>
      <channel-log-table><connection/><schema/><table/><timeout_days/></channel-log-table>
      <step-log-table><connection/><schema/><table/><timeout_days/></step-log-table>
      <metrics-log-table><connection/><schema/><table/><timeout_days/></metrics-log-table>
    </log>
    <maxdate><connection/><table/><field/><offset>0.0</offset><maxdiff>0.0</maxdiff></maxdate>
    <size_rowset>10000</size_rowset>
    <sleep_time_empty>50</sleep_time_empty>
    <sleep_time_full>50</sleep_time_full>
    <unique_connections>N</unique_connections>
    <feedback_shown>Y</feedback_shown>
    <feedback_size>50000</feedback_size>
    <using_thread_priorities>Y</using_thread_priorities>
    <shared_objects_file/>
    <capture_step_performance>N</capture_step_performance>
    <step_performance_capturing_delay>1000</step_performance_capturing_delay>
    <step_performance_capturing_size_limit>100</step_performance_capturing_size_limit>
    <dependencies/>
    <partitionschemas/>
    <slaveservers/>
    <clusterschemas/>
    <created_user>Anggota 2</created_user>
    <created_date>2026/12/08 21:40:00.000</created_date>
    <modified_user>Anggota 2</modified_user>
    <modified_date>2026/12/08 21:40:00.000</modified_date>
    <key_for_session_key>H4sIAAAAAAAAAAMAAAAAAAAAAAA=</key_for_session_key>
    <is_key_private>N</is_key_private>
  </info>
  <notepads>
    <notepad>
      <note>STAGE 2A (BRONZE -&gt; SILVER) — VALIDATE, FILTER &amp; CLEAN (SOAL 2.2 &amp; 2.3)
- Data Validator menangkap baris rusak ke pentaho/logs/${{ERROR_LOG_FILE}}.csv
- Filter membuang gender Unknown/Invalid &amp; Expired (11,19,20,21) -&gt; filtered_out_rows.csv
- Replace in String ubah ? -&gt; Unknown &amp; None -&gt; Not Tested; Drop weight, examide, citoglipton</note>
      <xloc>48</xloc>
      <yloc>32</yloc>
      <width>560</width>
      <heigth>76</heigth>
      <fontname>Segoe UI</fontname>
      <fontsize>9</fontsize>
      <fontbold>N</fontbold>
      <fontitalic>N</fontitalic>
      <fontcolorred>0</fontcolorred>
      <fontcolorgreen>0</fontcolorgreen>
      <fontcolorblue>0</fontcolorblue>
      <backgroundcolorred>217</backgroundcolorred>
      <backgroundcolorgreen>234</backgroundcolorgreen>
      <backgroundcolorblue>211</backgroundcolorblue>
      <bordercolorred>90</bordercolorred>
      <bordercolorgreen>140</bordercolorgreen>
      <bordercolorblue>90</bordercolorblue>
      <drawshadow>Y</drawshadow>
    </notepad>
    <notepad>
      <note>STAGE 2B — SILVER CHECKPOINTS (SIAP HANDOFF KE ANGGOTA 3)
- Atas: stg_encounters_mysql.csv (25 cols) -&gt; dibaca 03_load_mysql.ktr
- Bawah: stg_medications_mongodb.csv (30 cols) -&gt; dibaca 04_load_mongodb.ktr</note>
      <xloc>720</xloc>
      <yloc>32</yloc>
      <width>480</width>
      <heigth>60</heigth>
      <fontname>Segoe UI</fontname>
      <fontsize>9</fontsize>
      <fontbold>N</fontbold>
      <fontitalic>N</fontitalic>
      <fontcolorred>0</fontcolorred>
      <fontcolorgreen>0</fontcolorgreen>
      <fontcolorblue>0</fontcolorblue>
      <backgroundcolorred>207</backgroundcolorred>
      <backgroundcolorgreen>226</backgroundcolorgreen>
      <backgroundcolorblue>243</backgroundcolorblue>
      <bordercolorred>80</bordercolorred>
      <bordercolorgreen>120</bordercolorgreen>
      <bordercolorblue>180</bordercolorblue>
      <drawshadow>Y</drawshadow>
    </notepad>
  </notepads>
  <order>
    <hop><from>Read Bronze - Integrated CSV</from><to>Validate Clinical Data</to><enabled>Y</enabled></hop>
    <hop><from>Validate Clinical Data</from><to>Add Error Timestamp</to><enabled>Y</enabled></hop>
    <hop><from>Add Error Timestamp</from><to>Log Error Rows (CSV)</to><enabled>Y</enabled></hop>
    <hop><from>Validate Clinical Data</from><to>Filter Valid Non-Expired Patients</to><enabled>Y</enabled></hop>
    <hop><from>Filter Valid Non-Expired Patients</from><to>Log Filtered Out Rows</to><enabled>Y</enabled></hop>
    <hop><from>Filter Valid Non-Expired Patients</from><to>Handle Missing Values</to><enabled>Y</enabled></hop>
    <hop><from>Handle Missing Values</from><to>Drop Unused Cols &amp; Cast Types</to><enabled>Y</enabled></hop>
    <hop><from>Drop Unused Cols &amp; Cast Types</from><to>Select MySQL Schema (25 cols)</to><enabled>Y</enabled></hop>
    <hop><from>Select MySQL Schema (25 cols)</from><to>Silver Staging - MySQL CSV</to><enabled>Y</enabled></hop>
    <hop><from>Drop Unused Cols &amp; Cast Types</from><to>Select MongoDB Schema (30 fields)</to><enabled>Y</enabled></hop>
    <hop><from>Select MongoDB Schema (30 fields)</from><to>Silver Staging - MongoDB CSV</to><enabled>Y</enabled></hop>
  </order>

  <step>
    <name>Read Bronze - Integrated CSV</name>
    <type>CsvInput</type>
    <description>Membaca checkpoint Bronze 53 kolom hasil 01_extract_integrate.ktr</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <filename>${{Internal.Transformation.Filename.Directory}}/staging/${{BRONZE_FILE}}.csv</filename>
    <filename_field/>
    <rownum_field/>
    <include_filename>N</include_filename>
    <separator>,</separator>
    <enclosure>"</enclosure>
    <header>Y</header>
    <buffer_size>50000</buffer_size>
    <lazy_conversion>N</lazy_conversion>
    <add_filename_result>N</add_filename_result>
    <parallel>N</parallel>
    <newline_possible>N</newline_possible>
    <format>mixed</format>
    <encoding>UTF-8</encoding>
    <fields>
{xml_csv_input_fields(BRONZE_COLUMNS)}
    </fields>
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>96</xloc><yloc>240</yloc><draw>Y</draw></GUI>
  </step>

  <step>
    <name>Validate Clinical Data</name>
    <type>Validator</type>
    <description>Validasi integritas tipe angka, rentang lama rawat (1-14), dan status readmitted</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <validate_all>Y</validate_all>
    <concat_errors>Y</concat_errors>
    <concat_separator> | </concat_separator>
{validator_rules}
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>272</xloc><yloc>240</yloc><draw>Y</draw></GUI>
  </step>

  <step>
    <name>Add Error Timestamp</name>
    <type>SystemInfo</type>
    <description>Menambahkan waktu kejadian error untuk logging</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <fields>
      <field>
        <name>error_timestamp</name>
        <type>system date (variable)</type>
      </field>
    </fields>
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>272</xloc><yloc>400</yloc><draw>Y</draw></GUI>
  </step>

  <step>
    <name>Log Error Rows (CSV)</name>
    <type>TextFileOutput</type>
    <description>Mencatat baris yang gagal validasi ke file log error</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <separator>,</separator>
    <enclosure>"</enclosure>
    <enclosure_forced>N</enclosure_forced>
    <enclosure_fix_disabled>N</enclosure_fix_disabled>
    <header>Y</header>
    <footer>N</footer>
    <format>DOS</format>
    <compression>None</compression>
    <encoding>UTF-8</encoding>
    <endedLine/>
    <fileNameInField>N</fileNameInField>
    <fileNameField/>
    <create_parent_folder>Y</create_parent_folder>
    <file>
      <name>${{Internal.Transformation.Filename.Directory}}/logs/${{ERROR_LOG_FILE}}</name>
      <servlet_output>N</servlet_output>
      <do_not_open_new_file_init>N</do_not_open_new_file_init>
      <extention>csv</extention>
      <append>N</append>
      <split>N</split>
      <haspartno>N</haspartno>
      <add_date>N</add_date>
      <add_time>N</add_time>
      <SpecifyFormat>N</SpecifyFormat>
      <date_time_format/>
      <add_to_result_filenames>Y</add_to_result_filenames>
      <pad>N</pad>
      <fast_dump>N</fast_dump>
      <splitevery/>
    </file>
    <fields>
{error_log_fields_xml}
    </fields>
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>272</xloc><yloc>528</yloc><draw>Y</draw></GUI>
  </step>

  <step>
    <name>Filter Valid Non-Expired Patients</name>
    <type>FilterRows</type>
    <description>Membuang gender Unknown/Invalid dan pasien meninggal (discharge_disposition_id 11,19,20,21)</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <send_true_to>Handle Missing Values</send_true_to>
    <send_false_to>Log Filtered Out Rows</send_false_to>
    <compare>
      <condition>
        <negated>N</negated>
        <conditions>
          <condition>
            <negated>N</negated>
            <leftvalue>gender</leftvalue>
            <function>&lt;&gt;</function>
            <rightvalue/>
            <value>
              <name>constant</name>
              <type>String</type>
              <text>Unknown/Invalid</text>
              <length>-1</length>
              <precision>-1</precision>
              <isnull>N</isnull>
              <mask/>
            </value>
          </condition>
          <condition>
            <negated>Y</negated>
            <operator>AND</operator>
            <leftvalue>discharge_disposition_id</leftvalue>
            <function>IN LIST</function>
            <rightvalue/>
            <value>
              <name>constant</name>
              <type>String</type>
              <text>11;19;20;21</text>
              <length>-1</length>
              <precision>-1</precision>
              <isnull>N</isnull>
              <mask/>
            </value>
          </condition>
        </conditions>
      </condition>
    </compare>
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>448</xloc><yloc>240</yloc><draw>Y</draw></GUI>
  </step>

  <step>
    <name>Log Filtered Out Rows</name>
    <type>TextFileOutput</type>
    <description>Audit log baris pasien yang difilter keluar (gender invalid &amp; expired)</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <separator>,</separator>
    <enclosure>"</enclosure>
    <enclosure_forced>N</enclosure_forced>
    <enclosure_fix_disabled>N</enclosure_fix_disabled>
    <header>Y</header>
    <footer>N</footer>
    <format>DOS</format>
    <compression>None</compression>
    <encoding>UTF-8</encoding>
    <endedLine/>
    <fileNameInField>N</fileNameInField>
    <fileNameField/>
    <create_parent_folder>Y</create_parent_folder>
    <file>
      <name>${{Internal.Transformation.Filename.Directory}}/logs/filtered_out_rows</name>
      <servlet_output>N</servlet_output>
      <do_not_open_new_file_init>N</do_not_open_new_file_init>
      <extention>csv</extention>
      <append>N</append>
      <split>N</split>
      <haspartno>N</haspartno>
      <add_date>N</add_date>
      <add_time>N</add_time>
      <SpecifyFormat>N</SpecifyFormat>
      <date_time_format/>
      <add_to_result_filenames>Y</add_to_result_filenames>
      <pad>N</pad>
      <fast_dump>N</fast_dump>
      <splitevery/>
    </file>
    <fields>
{xml_text_output_fields(filtered_out_cols)}
    </fields>
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>448</xloc><yloc>400</yloc><draw>Y</draw></GUI>
  </step>

  <step>
    <name>Handle Missing Values</name>
    <type>ReplaceString</type>
    <description>Mengganti ? menjadi Unknown dan None menjadi Not Tested (regex eksak)</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <fields>
{xml_replace_fields()}
    </fields>
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>624</xloc><yloc>240</yloc><draw>Y</draw></GUI>
  </step>

  <step>
    <name>Drop Unused Cols &amp; Cast Types</name>
    <type>SelectValues</type>
    <description>Drop weight, examide, citoglipton; cast 13 kolom numerik ke Integer; COPY ke 2 cabang Silver</description>
    <distribute>N</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <fields>
      <select_unspecified>N</select_unspecified>
      <remove><name>weight</name></remove>
      <remove><name>examide</name></remove>
      <remove><name>citoglipton</name></remove>
{xml_int_meta_casts()}
    </fields>
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>800</xloc><yloc>240</yloc><draw>Y</draw></GUI>
  </step>

  <step>
    <name>Select MySQL Schema (25 cols)</name>
    <type>SelectValues</type>
    <description>Memilih 25 kolom terstruktur sesuai Data Contract tabel patient_encounters</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <fields>
{xml_select_fields(MYSQL_COLUMNS)}
      <select_unspecified>N</select_unspecified>
    </fields>
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>976</xloc><yloc>160</yloc><draw>Y</draw></GUI>
  </step>

  <step>
    <name>Silver Staging - MySQL CSV</name>
    <type>TextFileOutput</type>
    <description>Checkpoint Silver 25 kolom siap dibaca Anggota 3 (03_load_mysql.ktr)</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <separator>,</separator>
    <enclosure>"</enclosure>
    <enclosure_forced>N</enclosure_forced>
    <enclosure_fix_disabled>N</enclosure_fix_disabled>
    <header>Y</header>
    <footer>N</footer>
    <format>DOS</format>
    <compression>None</compression>
    <encoding>UTF-8</encoding>
    <endedLine/>
    <fileNameInField>N</fileNameInField>
    <fileNameField/>
    <create_parent_folder>Y</create_parent_folder>
    <file>
      <name>${{Internal.Transformation.Filename.Directory}}/staging/${{STG_MYSQL_FILE}}</name>
      <servlet_output>N</servlet_output>
      <do_not_open_new_file_init>N</do_not_open_new_file_init>
      <extention>csv</extention>
      <append>N</append>
      <split>N</split>
      <haspartno>N</haspartno>
      <add_date>N</add_date>
      <add_time>N</add_time>
      <SpecifyFormat>N</SpecifyFormat>
      <date_time_format/>
      <add_to_result_filenames>Y</add_to_result_filenames>
      <pad>N</pad>
      <fast_dump>N</fast_dump>
      <splitevery/>
    </file>
    <fields>
{xml_text_output_fields(MYSQL_COLUMNS, set(INT_COLUMNS))}
    </fields>
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>1168</xloc><yloc>160</yloc><draw>Y</draw></GUI>
  </step>

  <step>
    <name>Select MongoDB Schema (30 fields)</name>
    <type>SelectValues</type>
    <description>Memilih 30 field profil obat &amp; hasil lab sesuai Data Contract koleksi patient_medication_profiles</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <fields>
{xml_select_fields(MONGO_COLUMNS)}
      <select_unspecified>N</select_unspecified>
    </fields>
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>976</xloc><yloc>336</yloc><draw>Y</draw></GUI>
  </step>

  <step>
    <name>Silver Staging - MongoDB CSV</name>
    <type>TextFileOutput</type>
    <description>Checkpoint Silver 30 kolom siap dibaca Anggota 3 (04_load_mongodb.ktr)</description>
    <distribute>Y</distribute>
    <custom_distribution/>
    <copies>1</copies>
    <partitioning><method>none</method><schema_name/></partitioning>
    <separator>,</separator>
    <enclosure>"</enclosure>
    <enclosure_forced>N</enclosure_forced>
    <enclosure_fix_disabled>N</enclosure_fix_disabled>
    <header>Y</header>
    <footer>N</footer>
    <format>DOS</format>
    <compression>None</compression>
    <encoding>UTF-8</encoding>
    <endedLine/>
    <fileNameInField>N</fileNameInField>
    <fileNameField/>
    <create_parent_folder>Y</create_parent_folder>
    <file>
      <name>${{Internal.Transformation.Filename.Directory}}/staging/${{STG_MONGO_FILE}}</name>
      <servlet_output>N</servlet_output>
      <do_not_open_new_file_init>N</do_not_open_new_file_init>
      <extention>csv</extention>
      <append>N</append>
      <split>N</split>
      <haspartno>N</haspartno>
      <add_date>N</add_date>
      <add_time>N</add_time>
      <SpecifyFormat>N</SpecifyFormat>
      <date_time_format/>
      <add_to_result_filenames>Y</add_to_result_filenames>
      <pad>N</pad>
      <fast_dump>N</fast_dump>
      <splitevery/>
    </file>
    <fields>
{xml_text_output_fields(MONGO_COLUMNS, {"encounter_id", "patient_nbr"})}
    </fields>
    <attributes/>
    <cluster_schema/>
    <remotesteps><input/><output/></remotesteps>
    <GUI><xloc>1168</xloc><yloc>336</yloc><draw>Y</draw></GUI>
  </step>

  <step_error_handling>
    <error>
      <source_step>Validate Clinical Data</source_step>
      <target_step>Add Error Timestamp</target_step>
      <is_enabled>Y</is_enabled>
      <nr_valuename>error_count</nr_valuename>
      <descriptions_valuename>error_descriptions</descriptions_valuename>
      <fields_valuename>error_fields</fields_valuename>
      <codes_valuename>error_codes</codes_valuename>
      <max_errors/>
      <max_pct_errors/>
      <min_pct_rows/>
    </error>
  </step_error_handling>
  <slave-step-copy-partition-distribution/>
  <slave_transformation>N</slave_transformation>
  <attributes/>
</transformation>
"""


def main() -> None:
    pentaho_dir = Path(__file__).resolve().parent.parent / "pentaho"
    pentaho_dir.mkdir(parents=True, exist_ok=True)
    (pentaho_dir / "staging").mkdir(parents=True, exist_ok=True)
    (pentaho_dir / "staging" / ".gitkeep").touch(exist_ok=True)

    ktr_01 = pentaho_dir / "01_extract_integrate.ktr"
    ktr_02 = pentaho_dir / "02_validate_clean_split.ktr"

    ktr_01.write_text(build_01_extract_integrate(), encoding="utf-8")
    ktr_02.write_text(build_02_validate_clean_split(), encoding="utf-8")

    # Clean up previous superseded .ktr files so pentaho/ only holds Anggota 2's clean 01 & 02
    for old_name in ("etl_diabetes_readmission.ktr", "01_extract_transform_clean.ktr", "03_load_mongodb.ktr"):
        old_path = pentaho_dir / old_name
        if old_path.exists():
            old_path.unlink()

    print(f"Generated {ktr_01.name} ({ktr_01.stat().st_size} bytes)")
    print(f"Generated {ktr_02.name} ({ktr_02.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
