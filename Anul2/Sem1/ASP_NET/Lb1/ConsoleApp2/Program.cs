// See https://aka.ms/new-console-template for more information

internal class Program
{
    static void Palindrom(int numar)
    {
        int original = numar;
        int invers = 0;

        while (numar > 0) {
            int cifra = numar % 10;
            invers = invers * 10 + cifra;
            numar /= 10;
        }

        Console.WriteLine(original == invers);
    }

    static bool Par(int[] v, int n)
    {
        for (int i = 1; i < n; i++) {
            if ((v[i] + v[i - 1]) % 2 == 0) return false;
        }

        return true;
    }
    
    static void Main(string[] args)
    {
        int n = int.Parse(Console.ReadLine());
        int[] v = new int[n];

        for (int i = 0; i < n; i++) {
            v[i] = int.Parse(Console.ReadLine());
        }
        
        Console.WriteLine(Par(v, n));
    }
}
