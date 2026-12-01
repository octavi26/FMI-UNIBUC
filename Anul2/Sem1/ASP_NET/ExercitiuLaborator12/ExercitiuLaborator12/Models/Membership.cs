using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace ExercitiuLaborator12.Models
{
    public class Membership
    {
        [Key]
        public int Id { get; set; }

        [Required(ErrorMessage = "Titlul abonamentului este obligatoriu")]
        public string Titlu { get; set; }

        [Required(ErrorMessage = "Costul este obligatoriu")]
        [Range(1, int.MaxValue, ErrorMessage = "Valoarea trebuie sa fie un numar intreg pozitiv")]
        public int Valoare { get; set; }

        public DateTime DataEmitere { get; set; }

        [Required(ErrorMessage = "Selectarea salii este obligatorie")]
        public int GymId { get; set; }

        [ForeignKey("GymId")]
        public Gym? Gym { get; set; }
    }
}