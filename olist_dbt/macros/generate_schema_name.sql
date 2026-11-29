{% macro generate_schema_name(custom_schema_name, node) -%}

    {%- set default_schema = target.schema -%}
    
    {%- if custom_schema_name is none -%}
        {# If no custom schema is defined, use the profile schema (Analytics) #}
        {{ default_schema }}
    {%- else -%}
        {# If a custom schema is defined, use ONLY the custom name #}
        {{ custom_schema_name | trim }}
    {%- endif -%}

{%- endmacro %}