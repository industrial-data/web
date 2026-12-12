"""Metric display scales for the OpenMV tower and its published model rules."""

# A thousand standard cubic feet per day, retaining the source reference conditions.
GAS_RATE = 1000 * 0.3048**3 / 24
LIQUID_RATE = 1000 * 0.158987294928 / 24  # thousand barrels per day


def celsius(value):
    return (value - 32) * 5 / 9


def gas_flow(value):
    return value * GAS_RATE


# Boundary records must remain in the same leaf after conversion. The workbook
# extracts store five decimal places, so use the same precision for the splits.
SPLITS = [round(x, 5) for x in (celsius(151.6495), gas_flow(315.2029), gas_flow(429.8535))]
