import matplotlib.pyplot as plt
import numpy as np

def gold():
    N = 31
    M = 10

    def reg(s, taps):
        result = []

        for i in range(N):
            result.append(s & 1)

            bit = 0
            for tap in taps:
                bit ^= (s >> (M - tap)) & 1

            s = (s >> 1) | (bit << (M - 1))

        return result

    a = reg(9, [10, 3])
    b = reg(16, [10, 6, 5, 3, 2, 1])

    return [a[i] ^ b[i] for i in range(N)]


gold_bits = gold()

print("Последовательность Голда:")
print(gold_bits)

#------------------------------------------------------------

name = input("\nВведите имя и фамилию латиницей: ")

data = []

for char in name:
    bits = format(ord(char), '08b')

    for bit in bits:
        data.append(int(bit))


print("\nASCII-коды символов:")

for char in name:
    print(char, "=", format(ord(char), '08b'))

print("\nБитовая последовательность данных:")
print(data)

print("Количество символов:", len(name))
print("Количество бит:", len(data))

plt.figure(figsize=(12, 4))
plt.step(range(len(gold_bits)), gold_bits, where='post')
plt.xlabel("Номер бита")
plt.ylabel("Значение")
plt.title("Последовательность Голда")
plt.grid()
plt.show()

plt.figure(figsize=(12, 4))
plt.step(range(len(data)), data, where='post')
plt.xlabel("Номер бита")
plt.ylabel("Значение")
plt.title("ASCII-последовательность имени и фамилии")
plt.grid()
plt.show()

#------------------------------------------------------------

def crc(data):
    generator = [1, 0, 1, 0, 1, 1, 1, 1]

    bits = data.copy() + [0] * 7

    for i in range(len(data)):
        if bits[i] == 1:
            for j in range(len(generator)):
                bits[i + j] ^= generator[j]

    return bits[-7:]

#------------------------------------------------------------

crc_bits = crc(data)

data_crc = data + crc_bits

print("\nCRC:")
print(crc_bits)

print("\nДанные вместе с CRC:")
print(data_crc)

print("Длина CRC:", len(crc_bits))
print("Длина данных с CRC:", len(data_crc))

#------------------------------------------------------------

transmitted_bits = gold_bits + data_crc

print("\nПолная передаваемая последовательность:")
print(transmitted_bits)

print("Длина последовательности Голда:", len(gold_bits))
print("Длина данных с CRC:", len(data_crc))
print("Общая длина:", len(transmitted_bits))

plt.figure(figsize=(14, 4))
plt.step(range(len(transmitted_bits)), transmitted_bits, where='post')
plt.xlabel("Номер бита")
plt.ylabel("Значение")
plt.title("Полная передаваемая битовая последовательность")
plt.grid()
plt.show()

#------------------------------------------------------------

N = 10

signal_bits = []

for bit in transmitted_bits:
    for i in range(N):
        signal_bits.append(bit)

print("\nВременные отсчёты сигнала:")
print(signal_bits)

print("Количество бит:", len(transmitted_bits))
print("Отсчётов на один бит:", N)
print("Общее количество отсчётов:", len(signal_bits))

plt.figure(figsize=(14, 4))
plt.plot(signal_bits)
plt.xlabel("Номер отсчёта")
plt.ylabel("Амплитуда")
plt.title("Сформированный временной сигнал")
plt.grid()
plt.show()

#------------------------------------------------------------

Signal = [0] * (2 * len(signal_bits))

position = int(input("\nВведите позицию вставки сигнала: "))

Signal[position:position + len(signal_bits)] = signal_bits

print("\nДлина массива Signal:", len(Signal))
print("Позиция начала сигнала:", position)
print("Позиция конца сигнала:", position + len(signal_bits) - 1)

plt.figure(figsize=(14, 4))
plt.plot(Signal)
plt.xlabel("Номер отсчёта")
plt.ylabel("Амплитуда")
plt.title("Сигнал в нулевом массиве")
plt.grid()
plt.show()

#------------------------------------------------------------

sigma = float(input("\nВведите уровень шума sigma: "))

noise = np.random.normal(0, sigma, len(Signal))

received_signal = np.array(Signal) + noise

print("\nДлина зашумленного сигнала:", len(received_signal))

plt.figure(figsize=(14, 4))
plt.plot(noise)
plt.xlabel("Номер отсчёта")
plt.ylabel("Амплитуда")
plt.title("Гауссовский шум")
plt.grid()
plt.show()

plt.figure(figsize=(14, 4))
plt.plot(received_signal)
plt.xlabel("Номер отсчёта")
plt.ylabel("Амплитуда")
plt.title("Принятый зашумленный сигнал")
plt.grid()
plt.show()

#------------------------------------------------------------

gold_signal = np.repeat(gold_bits, N).astype(float)

received_full = received_signal.copy()

gold_centered = gold_signal - np.mean(gold_signal)

correlation_normalized = []

for i in range(len(received_full) - len(gold_signal) + 1):
    segment = received_full[i:i + len(gold_signal)]

    segment_centered = segment - np.mean(segment)

    numerator = np.sum(segment_centered * gold_centered)

    denominator = np.sqrt(
        np.sum(segment_centered ** 2) *
        np.sum(gold_centered ** 2)
    )

    correlation_normalized.append(numerator / denominator)

correlation_normalized = np.array(correlation_normalized)

start_position = np.argmax(correlation_normalized)

peak_value = correlation_normalized[start_position]

print("Положение пика корреляции:", start_position)
print("Значение пика корреляции:", peak_value)

plt.figure(figsize=(14, 4))
plt.plot(correlation_normalized, label="Нормированная корреляция")

plt.scatter(start_position, peak_value, color="red",
            label="Пик корреляции", zorder=5)

plt.axvline(start_position, color="red", linestyle="--")

plt.annotate(
    f"Пик: {peak_value:.4f}\nПозиция: {start_position}",
    xy=(start_position, peak_value),
    xytext=(start_position + 100, peak_value - 0.15),
    arrowprops=dict(arrowstyle="->")
)

plt.xlabel("Номер отсчета")
plt.ylabel("Нормированная корреляция")
plt.title("Нормированная корреляция последовательности Голда")
plt.legend()
plt.grid()
plt.show()

print("\nРезультаты корреляционного приема:")
print("Начало принятого сигнала:", start_position)
print("Реальная позиция начала сигнала:", position)
print("Максимум нормированной корреляции:",
      correlation_normalized[start_position])

plt.figure(figsize=(14, 4))
plt.plot(correlation_normalized)
plt.xlabel("Номер отсчета")
plt.ylabel("Нормированная корреляция")
plt.title("Нормированная корреляция последовательности Голда")
plt.grid()
plt.show()

received_signal = received_full[start_position:]

print("Длина сигнала после синхронизации:", len(received_signal))

#------------------------------------------------------------

gold_length = len(gold_bits) * N

received_data = received_signal[gold_length:gold_length + len(data_crc) * N]

received_bits = []

for i in range(0, len(received_data), N):
    samples = received_data[i:i + N]
    average = np.mean(samples)

    if average > 0.5:
        received_bits.append(1)
    else:
        received_bits.append(0)

print("\nКоличество восстановленных битов:", len(received_bits))
print("Ожидаемое количество битов:", len(data_crc))


#------------------------------------------------------------

received_crc = received_bits[-7:]
received_message = received_bits[:-7]

check_crc = crc(received_message)

print("\nCRC передатчика:", crc_bits)
print("CRC приемника:", received_crc)

if check_crc == received_crc:
    print("Ошибок в сообщении не обнаружено.")

    text = ""

    for i in range(0, len(received_message), 8):
        byte = received_message[i:i + 8]
        value = int(''.join(map(str, byte)), 2)
        text += chr(value)

    print("Восстановленное сообщение:", text)

else:
    print("Обнаружена ошибка передачи!")

#------------------------------------------------------------

fs = 10000

N_short = 10
N_normal = 20
N_long = 40

signal_short = np.repeat(transmitted_bits, N_short)
signal_normal = np.repeat(transmitted_bits, N_normal)
signal_long = np.repeat(transmitted_bits, N_long)

def spectrum(signal, fs):
    fft_result = np.fft.rfft(signal)
    amplitude = np.abs(fft_result) / len(signal)
    frequency = np.fft.rfftfreq(len(signal), 1 / fs)

    return frequency, amplitude

f1, s1 = spectrum(signal_short, fs)
f2, s2 = spectrum(signal_normal, fs)
f3, s3 = spectrum(signal_long, fs)

plt.figure(figsize=(14, 5))

plt.plot(f1, s1, label="Короткий символ (N=10)")
plt.plot(f2, s2, label="Обычный символ (N=20)")
plt.plot(f3, s3, label="Длинный символ (N=40)")

plt.xlabel("Частота, Гц")
plt.ylabel("Амплитуда")
plt.title("Сравнение спектров при разной длительности символа")
plt.legend()
plt.grid()
plt.show()

#------------------------------------------------------------

f_tx, s_tx = spectrum(Signal, fs)
f_rx, s_rx = spectrum(received_full, fs)

plt.figure(figsize=(14, 5))

plt.plot(f_tx, s_tx, label="Переданный сигнал")
plt.plot(f_rx, s_rx, label="Зашумленный сигнал", alpha=0.7)

plt.xlabel("Частота, Гц")
plt.ylabel("Амплитуда")
plt.title("Спектры переданного и принятого сигналов")
plt.legend()
plt.grid()
plt.show()

errors = np.sum(np.array(data_crc) != np.array(received_bits))
ber = errors / len(data_crc)

print("Количество ошибочных битов:", errors)
print("BER:", ber)

sigma_values = np.arange(0, 5.5, 0.5)
ber_values = []

gold_signal = np.repeat(gold_bits, N).astype(float)
gold_centered = gold_signal - np.mean(gold_signal)

for sigma in sigma_values:

    errors = 0
    total_bits = 0

    for j in range(100):

        noise = np.random.normal(0, sigma, len(Signal))
        received_full = Signal + noise

        correlation_normalized = []

        for i in range(len(received_full) - len(gold_signal) + 1):

            segment = received_full[i:i + len(gold_signal)]
            segment_centered = segment - np.mean(segment)

            numerator = np.sum(segment_centered * gold_centered)

            denominator = np.sqrt(
                np.sum(segment_centered ** 2) *
                np.sum(gold_centered ** 2)
            )

            if denominator != 0:
                correlation_normalized.append(numerator / denominator)
            else:
                correlation_normalized.append(0)

        start_position = np.argmax(correlation_normalized)

        received_signal = received_full[start_position:]

        received_data = received_signal[
            len(gold_bits) * N:
            len(gold_bits) * N + len(data_crc) * N
        ]

        received_bits = []

        for i in range(len(data_crc)):
            bit_signal = received_data[i * N:(i + 1) * N]

            if np.mean(bit_signal) > 0.5:
                received_bits.append(1)
            else:
                received_bits.append(0)

        errors += np.sum(
            np.array(data_crc) != np.array(received_bits)
        )

        total_bits += len(data_crc)

    ber = errors / total_bits
    ber_values.append(ber)

    print("Sigma:", round(sigma, 2), "BER:", ber)


plt.figure(figsize=(9, 5))

plt.plot(sigma_values, ber_values, marker="o")

plt.xlabel("Уровень шума sigma")
plt.ylabel("BER")
plt.title("Зависимость BER от уровня шума")
plt.grid()
plt.show()