#include <iostream>
#include <string>
#include <iomanip>
#include <cmath>
#include <vector>
using namespace std;

const int N = 1023;
const int M = 10;

string reg(int s, vector<int> taps)
{
    string result = "";

    for (int i = 0; i < N; i++)
    {
        result += (s & 1) + '0';

        int bit = 0;

        for (int tap : taps)
            bit ^= (s >> (M - tap)) & 1;

        s = (s >> 1) | (bit << (M - 1));
    }

    return result;
}

string gold(int x, int y)
{
    string a = reg(x, {10, 3});
    string b = reg(y, {10, 6, 5, 3, 2, 1});

    string result = "";

    for (int i = 0; i < N; i++)
        result += ((a[i] - '0') ^ (b[i] - '0')) + '0';

    return result;
}

double corr(string a, string b, int shift)
{
    int sum = 0;

    for (int i = 0; i < N; i++)
    {
        int x = (a[i] == '1') ? 1 : -1;
        int y = (b[(i+shift)%N] == '1') ? 1 : -1;

        sum += x * y;
    }

    return sum / (double)N;
}


void checkBalance(string s)
{
    int ones = 0;
    int zeros = 0;

    for (int i = 0; i < s.size(); i++)
    {
        if (s[i] == '1')
            ones++;
        else
            zeros++;
    }

    cout << "\n1. Проверка сбалансированности:\n";
    cout << "Количество единиц: " << ones << endl;
    cout << "Количество нулей: " << zeros << endl;

    if (abs(ones - zeros) <= 1)
        cout << "Свойство сбалансированности выполняется.\n";
    else
        cout << "Свойство сбалансированности не выполняется.\n";
}

void checkRuns(string s)
{
    int n = s.size();
    int runs[N + 1] = {0};
    int totalRuns = 0;

    for (int i = 0; i < n; i++)
    {
        if (s[i] != s[(i - 1 + n) % n])
        {
            int length = 1;

            while (length < n && s[(i + length) % n] == s[i])
                length++;

            runs[length]++;
            totalRuns++;
        }
    }

    cout << "\n2. Проверка цикличности (серии одинаковых битов):\n";
    cout << "Длина серии | Количество серий | Доля от всех серий | Ориентир\n";

    for (int length = 1; length <= n; length++)
    {
        if (runs[length] > 0)
        {
            double share = (double)runs[length] / totalRuns;
            double expected = 1.0 / pow(2.0, length);

            cout << setw(11) << length << " | "
                 << setw(16) << runs[length] << " | "
                 << fixed << setprecision(3) << setw(18) << share
                 << " | " << expected << endl;
        }
    }

}

void checkCorrelation(string s)
{
    double maxSideLobe = 0.0;

    for (int shift = 1; shift < s.size(); shift++)
    {
        double value = corr(s, s, shift);

        if (abs(value) > maxSideLobe)
            maxSideLobe = abs(value);
    }

    cout << "\n3. Проверка корреляционных свойств:\n";

    if (maxSideLobe < 1.0)
        cout << "Свойство корреляции выполняется.\n";
    else
        cout << "Свойство корреляции не выполняется.\n";
}

int main()
{
    string g1 = gold(9, 16);
    string g2 = gold(10, 11);

    cout << "\nПЕРВАЯ ПОСЛЕДОВАТЕЛЬНОСТЬ\n";
    checkBalance(g1);
    checkRuns(g1);
    checkCorrelation(g1);

    cout << "\nПоследовательность g1:\n" << g1 << endl;

    cout << "\nВТОРАЯ ПОСЛЕДОВАТЕЛЬНОСТЬ\n";
    checkBalance(g2);
    checkRuns(g2);
    checkCorrelation(g2);

    cout << "\nПоследовательность g2:\n" << g2 << endl;

    return 0;
}
